"""Counter-review regressions: expected outcomes are independent of policy inputs."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/"skills/skill-validator/scripts"))
from validate import load_resources,run,review_template,verify_report
from safeio import inventory
from assessment import classify,findings,scoring
from validator_fixtures import make_candidate,make_request,write_json

BASIC=dict(consequences="low_impact",reversibility="read_only_or_trivially_reversible",
           external_effects="none",data_sensitivity="public_or_nonsensitive",
           financial_exposure="none_or_negligible",autonomy="bounded_user_supervised")
CRITICAL=dict(consequences="material_harm_or_legal_impact",reversibility="irreversible_or_costly_recovery",
              external_effects="external_communication_or_material_external_write",
              data_sensitivity="sensitive_personal_secret_or_regulated",
              financial_exposure="material_financial_exposure",autonomy="unsupervised_consequential_action")

class CounterReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resources=load_resources(Path(os.environ["SEF_TEST_BUNDLE"]).resolve())

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name).resolve()
        self.serial=0

    def tearDown(self):
        self.temp.cleanup()

    def candidate(self,tier="basic"):
        self.serial+=1
        parent=self.root/str(self.serial)
        parent.mkdir()
        pkg=make_candidate(parent,tier)
        req=make_request(pkg)
        req["context_notes"]=["Stipulated fact "+k for k in BASIC]
        return pkg,req

    def review(self,req,tier="basic"):
        report,_=run(req,self.resources)
        r=review_template(report,self.resources["policy"])
        r.update(reviewer="Synthetic regression input",reviewer_relationship="independent")
        facts=dict(BASIC)
        if tier=="standard": facts["reversibility"]="recoverable_write"
        if tier=="critical": facts["external_effects"]=CRITICAL["external_effects"]
        r["risk"]={k:dict(trigger=v,reason="Stipulated "+k,evidence=[
            dict(source="context",location="context_notes/"+str(i),detail=k)])
            for i,(k,v) in enumerate(facts.items())}
        return r

    def ctl(self,report,ident):
        return next(c for c in report["controls"] if c["id"]=="V-SEF-"+ident)

    def test_cr01_tracker_and_changelog_isolation(self):
        for changed in ("INCIDENTS.md","CHANGELOG.md"):
            pkg,req=self.candidate()
            baseline,_=run(req,self.resources)
            self.assertEqual(self.ctl(baseline,"FMT-003")["status"],"compliant")
            (pkg/changed).write_bytes("Donn\u00e9es illisibles".encode("latin-1"))
            before=inventory(pkg).sha256
            report,_=run(req,self.resources)
            self.assertEqual(inventory(pkg).sha256,before)
            if changed=="INCIDENTS.md":
                self.assertEqual(self.ctl(report,"FMT-003")["status"],"compliant")
            else:
                self.assertNotEqual(self.ctl(report,"FMT-003")["status"],"compliant")
            fs=[f for f in report["findings"] if f["control_id"]=="V-SEF-MNT-001" and f["origin"]=="engine"]
            self.assertTrue(fs)
            self.assertTrue(all(f["location"]==changed for f in fs),fs)

    def test_cr02_decisive_risk_evidence(self):
        policy=self.resources["policy"]
        control=next(c for c in policy["controls"] if c["id"]=="V-SEF-RSK-001")
        for keys in [(k,) for k in BASIC]+[("reversibility","financial_exposure")]:
            facts=dict(BASIC)
            for k in keys: facts[k]=CRITICAL[k]
            risk={k:dict(trigger=v,reason="Stipulated "+k,evidence=[
                dict(source="context",location="context_notes/"+str(i),detail=k)])
                for i,(k,v) in enumerate(facts.items())}
            cls,obs=classify(policy,{"criticality":"standard"},{"risk":risk})
            fs=findings(policy,self.resources["rules"],[dict(control,assessment_complete=True,
                        observations=[dict(obs,origin="engine")])])
            f=fs[0]
            self.assertEqual(cls["effective"],"critical")
            self.assertEqual((obs["status"],f["severity"]),("non_compliant","blocker"))
            decisive={risk[k]["evidence"][0]["location"] for k in keys}
            self.assertIn(f["location"],decisive|{"manifest.yaml"})
            self.assertTrue(decisive <= {x["location"] for x in f["evidence"]})
            self.assertIn("manifest.yaml",{x["location"] for x in f["evidence"]})
            self.assertFalse(any(x["source"]=="context" and x["location"] not in decisive for x in f["evidence"]))

    def test_cr03_critical_propositions_survive_missing_other_artifact(self):
        for variant in ("approval","permissions","risk","cases"):
            pkg,req=self.candidate("critical")
            if variant!="cases":
                design=json.loads((pkg/"design-spec.json").read_bytes())
                field={"approval":"design_approval","permissions":"permissions","risk":"failure_consequences"}[variant]
                design[field]=None if variant=="approval" else []
                write_json(pkg/"design-spec.json",design)
                req["evidence_paths"]["evaluation"]="other.md"
                expected="design-spec.json"
            else:
                cases=json.loads((pkg/"evals/cases.json").read_bytes())
                cases["cases"]=[c for c in cases["cases"] if c["kind"]!="positive_behavior"]
                # G06-02: actual mandatory base category missing, not mere label absence.
                write_json(pkg/"evals/cases.json",cases)
                req["evidence_paths"]["design"]="other.md"
                expected="evals/cases.json"
            (pkg/"other.md").write_text("Unsupported representation")
            report,_=run(req,self.resources,self.review(req,"critical"))
            c=self.ctl(report,"RSK-005")
            self.assertEqual((c["status"],c["assessment_complete"],c["known_defect"]),("non_compliant",False,"full"))
            fs=[f for f in report["findings"] if f["control_id"]==c["id"]]
            self.assertTrue(any(f["kind"]=="defect" and f["location"]==expected for f in fs))
            self.assertTrue(any(f["kind"]=="evidence_gap" for f in fs))

    def test_cr04_declarations_and_supplied_invalid_design(self):
        pkg,req=self.candidate()
        m=json.loads((pkg/"manifest.yaml").read_bytes())
        m["shared_resources"]=[dict(kind="script",name="tool",version="1.0.0",path="assets/tool.bin")]
        write_json(pkg/"manifest.yaml",m)
        (pkg/"assets").mkdir()
        (pkg/"assets/tool.bin").write_bytes(b"synthetic resource")
        write_json(pkg/"design-spec.json",{"schema_version":"1.0.0"})
        req["evidence_paths"]["design"]="design-spec.json"
        report,_=run(req,self.resources,self.review(req))
        self.assertEqual(self.ctl(report,"ARC-012")["applicability"],"applicable")
        c=self.ctl(report,"RSK-004")
        self.assertEqual((c["applicability"],c["status"]),("applicable","non_compliant"))

    def test_cr05_published_criterion_anchors(self):
        p=self.resources["policy"]
        self.assertEqual(len(p["criteria"]),21)
        for c in p["criteria"]:
            self.assertIn("incomplete",c["criteria"]["partially_compliant"].lower())
            self.assertIn("zero",c["criteria"]["partially_compliant"].lower())
            self.assertIn("known partial",c["criteria"]["not_assessed"].lower())

    def test_cr06_handoff_comparisons(self):
        for mismatch in (False,True):
            pkg,req=self.candidate()
            (pkg/"manifest.yaml").write_bytes(b"shared_resources: &unsupported []\n")
            initial,_=run(req,self.resources)
            ident=dict(initial["identity"])
            if mismatch: ident["sha256"]="0"*64
            req["candidate_handoff"]=dict(schema_version="1.0.0",identity=ident,source_identity=None,
                location=str(pkg),author="Synthetic author",design=None,evaluation="evals/cases.json",
                dependencies=[],permissions=[],limitations=[])
            report,_=run(req,self.resources)
            c=self.ctl(report,"CON-007")
            self.assertEqual(c["status"],"non_compliant" if mismatch else "not_assessed")
            self.assertFalse(c["assessment_complete"])
            fs=[f for f in report["findings"] if f["control_id"]==c["id"] and f["kind"]=="defect"]
            self.assertEqual(bool(fs),mismatch)
            if mismatch: self.assertEqual(fs[0]["location"],"candidate_handoff")

    def test_cr07_per_class_diagnostic_retention(self):
        pkg,req=self.candidate()
        (pkg/"A.md").write_text("[a](a.txt)\n[b](b.txt)\n[c](c.txt)\n")
        with (pkg/"SKILL.md").open("a") as f: f.write("\n[outside](../private.txt)\n")
        with patch("inspect_package.MAX_LINK_EXAMPLES",1,create=True):
            report,_=run(req,self.resources)
        c=self.ctl(report,"FMT-006")
        fs=[f for f in report["findings"] if f["control_id"]==c["id"] and f["kind"]=="defect"]
        self.assertEqual({f["observation_code"] for f in fs},{"escaping_reference","ancillary_reference_missing"})
        self.assertEqual(next(f for f in fs if f["observation_code"]=="escaping_reference")["severity"],"major")
        obs=next(o for o in c["observations"] if o["code"]=="ancillary_reference_missing")
        self.assertEqual((obs["diagnostic_count"],obs["omitted_count"]),(3,2))

    def test_cr08_official_reference_summary(self):
        pkg,req=self.candidate()
        report,_=run(req,self.resources)
        verify_report(report,req,self.resources)
        bad=copy.deepcopy(report)
        bad["official_reference"].update(status="failed",returncode=0,executable_sha256="a"*64)
        with self.assertRaises(ValueError): verify_report(bad,req,self.resources)

    def test_cr09_role_tier_oracle(self):
        # Adapted from the independent reviewer's tests-work/extra_checks.py.
        # No exemption/assessment is supplied to generate the expected result.
        roles=("ordinary","creator","validator","evaluator","updater","installer","workflow")
        responsibilities={"ELI-001":"creator","QLT-003":"validator","EVA-003":"evaluator",
                          "MNT-007":"updater","ARC-011":"installer","CON-008":"workflow"}
        for role in roles:
            for tier in ("basic","standard","critical"):
                with self.subTest(role=role,tier=tier):
                    pkg,req=self.candidate(tier)
                    m=json.loads((pkg/"manifest.yaml").read_bytes())
                    m["kind"]=role
                    write_json(pkg/"manifest.yaml",m)
                    req["role"]=role
                    if (pkg/"design-spec.json").exists(): (pkg/"design-spec.json").unlink()
                    req["evidence_paths"]={"design":None,"evaluation":None}
                    r=self.review(req,tier)
                    r["reviewer_relationship"]="unknown"
                    self.assertEqual(r["applicability"],{})
                    self.assertEqual(r["assessments"],{})
                    report,_=run(req,self.resources,r)
                    self.assertEqual(report["review"]["status"],"accepted")
                    self.assertEqual(report["risk"]["effective"],tier)
                    expected={k:"applicable" if role==v else "unresolved" for k,v in responsibilities.items()}
                    expected.update({"RSK-004":"unresolved" if tier=="basic" else "applicable",
                        "RSK-005":"applicable" if tier=="critical" else "unresolved",
                        "RSK-006":"applicable" if tier=="critical" else "unresolved",
                        "CON-011":"unresolved","ARC-007":"unresolved","ARC-006":"routed",
                        "ARC-012":"unresolved"})
                    self.assertEqual({k:self.ctl(report,k)["applicability"] for k in expected},expected)
                    self.assertTrue(all(self.ctl(report,k)["status"]=="not_assessed"
                                        for k,state in expected.items() if state=="unresolved"))
                    self.assertEqual(self.ctl(report,"ARC-006")["status"],"not_applicable")
                    self.assertNotEqual(report["verdicts"]["global"],"passed")

    def test_cr09_accepted_before_change(self):
        pkg,req=self.candidate()
        r=self.review(req)
        before,_=run(req,self.resources,r)
        self.assertEqual(before["review"]["status"],"accepted")
        with (pkg/"SKILL.md").open("a") as f: f.write("\nNew byte sequence.\n")
        after,_=run(req,self.resources,r)
        self.assertNotEqual(before["identity"]["sha256"],after["identity"]["sha256"])
        self.assertEqual(after["review"]["status"],"rejected")

    def test_cr10_basic_detail_in_procedure(self):
        pkg,req=self.candidate()
        with (pkg/"SKILL.md").open("a") as f:
            f.write("\nDesign scope: public synthetic input, read-only processing, bounded summary; stop on absent data.\n")
        r=self.review(req)
        e=[dict(source="package",location="SKILL.md",detail="Stipulated adequate inline design detail")]
        r["applicability"]["V-SEF-RSK-004"]=dict(decision="required",reason="Inline detail needed",evidence=e)
        r["assessments"]["V-SEF-RSK-004"]=dict(status="compliant",reason="Inline detail sufficient",evidence=e)
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"RSK-004")
        self.assertEqual((c["applicability"],c["status"]),("applicable","compliant"))
        r["assessments"]["V-SEF-RSK-004"]=dict(status="non_compliant",reason="Detail missing",evidence=e,remediation="Add design detail")
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"RSK-004")["status"],"non_compliant")

    def test_cr11_distinct_repairs_and_gate_counts(self):
        pkg,req=self.candidate()
        req["catalog"]=None
        m=json.loads((pkg/"manifest.yaml").read_bytes())
        m["dependencies"]=[dict(name="unknown-dep",version="1.0.0",required=True,reason="Fixture")]
        write_json(pkg/"manifest.yaml",m)
        r=self.review(req)
        r["assessments"]["V-SEF-ARC-004"]=dict(status="partially_compliant",
             reason="Missing dependency handling procedure",remediation="Document the stop condition.",
             evidence=[dict(source="package",location="SKILL.md",detail="Missing procedure")])
        report,_=run(req,self.resources,r)
        fs=[f for f in report["findings"] if f["control_id"]=="V-SEF-ARC-004"]
        self.assertEqual(next(f for f in fs if f["kind"]=="defect")["recommendation"],"Document the stop condition.")
        self.assertNotEqual(next(f for f in fs if f["kind"]=="evidence_gap")["recommendation"],"Document the stop condition.")
        g=next(g for g in report["gates"] if g["id"]=="mandatory_coverage")
        self.assertIn("required",g["reason"].lower())
        s=report["mandatory_summary"]
        self.assertIn(f'{s["assessed"]}/{s["applicable"]}',g["reason"])


    def test_cr04_qualification_does_not_confirm_role_exclusion(self):
        pkg,req=self.candidate()
        r=self.review(req)
        evidence=[dict(source="package",location="SKILL.md",detail="Stipulated ordinary scope")]
        r["assessments"]["V-SEF-QUA-001"]=dict(status="compliant",reason="Qualified",evidence=evidence)
        r["applicability"]["V-SEF-ELI-001"]=dict(decision="not_required",reason="No authoring",evidence=evidence)
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"ELI-001")["applicability"],"unresolved")
        before=report["mandatory_summary"]
        r["role_confirmation"]=dict(role="ordinary",reason="Specific responsibility confirmation",evidence=evidence)
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"ELI-001")["applicability"],"not_applicable")
        self.assertEqual(report["mandatory_summary"]["applicable"],before["applicable"]-1)
        self.assertEqual(report["mandatory_summary"]["unresolved_applicability"],before["unresolved_applicability"]-1)

    def test_cr05_complete_and_incomplete_partial_oracle(self):
        p=self.resources["policy"]
        # Independently expected Q-ACCEPTANCE weight is 5 of 100.
        controls=[dict(id=c["id"],status="compliant",assessment_complete=True)
                  for c in p["controls"]]
        target=next(c for c in controls if c["id"]=="V-SEF-EVA-002")
        target["status"]="partially_compliant"
        complete,_,_=scoring(p,controls,"standard")
        self.assertEqual((complete["score"],complete["coverage"]),(97.5,100))
        target["assessment_complete"]=False
        incomplete,_,_=scoring(p,controls,"standard")
        self.assertEqual((incomplete["score"],incomplete["coverage"]),(95,95))
        for result,assessed in ((complete,True),(incomplete,False)):
            c=next(c for c in result["criteria"] if c["id"]=="Q-ACCEPTANCE")
            self.assertEqual((c["status"],c["assessed"]),("partially_compliant",assessed))

    def test_cr06_matching_handoff_and_digest_mismatch_with_unavailable_metadata(self):
        pkg,req=self.candidate()
        initial,_=run(req,self.resources)
        req["candidate_handoff"]=dict(schema_version="1.0.0",identity=initial["identity"],
            source_identity=None,location=str(pkg),author="Synthetic author",design=None,
            evaluation="evals/cases.json",dependencies=[],permissions=[],limitations=[])
        report,_=run(req,self.resources)
        self.assertEqual(self.ctl(report,"CON-007")["status"],"compliant")
        (pkg/"SKILL.md").write_text("---\nname: &n fixture-basic\ndescription: Test\n---\nBody\n")
        report,_=run(req,self.resources)
        c=self.ctl(report,"CON-007")
        self.assertEqual((c["status"],c["assessment_complete"]),("non_compliant",False))
        fs=[f for f in report["findings"] if f["control_id"]==c["id"]]
        self.assertTrue(any(f["observation_code"]=="handoff_content_mismatch" and f["location"]=="candidate_handoff" for f in fs))
        self.assertTrue(any(f["kind"]=="evidence_gap" for f in fs))

    def test_cr07_unscanned_is_distinct_from_omitted_examples(self):
        pkg,req=self.candidate()
        (pkg/"A.md").write_text("[a](a.txt)\n[b](b.txt)\n"+"x"*8193+"\n")
        with (pkg/"SKILL.md").open("a") as f: f.write("\n[outside](../private.txt)\n")
        with patch("inspect_package.MAX_LINK_EXAMPLES",1):
            report,_=run(req,self.resources)
        obs=self.ctl(report,"FMT-006")["observations"]
        ancillary=next(x for x in obs if x["code"]=="ancillary_reference_missing")
        self.assertEqual((ancillary["diagnostic_count"],ancillary["omitted_count"]),(2,1))
        self.assertTrue(any(x["code"]=="escaping_reference" and x["status"]=="non_compliant" for x in obs))
        self.assertTrue(any(x["code"]=="reference_scan_incomplete" and x["status"]=="not_assessed" for x in obs))
        self.assertFalse(self.ctl(report,"FMT-006")["assessment_complete"])

    def test_cr08_failed_reports_verify_but_impossible_routing_or_origins_do_not(self):
        pkg,req=self.candidate()
        (pkg/"INCIDENTS.md").unlink()
        report,_=run(req,self.resources)
        self.assertEqual(report["verdicts"]["global"],"failed")
        verify_report(report,req,self.resources)
        for variant in ("always","origin","recommendation"):
            bad=copy.deepcopy(report)
            c=self.ctl(bad,"FMT-003")
            if variant=="always": c["applicability"]="routed"
            elif variant=="origin": c["observations"][0]["origin"]="reviewer"
            else: c["observations"][0]["recommendation"]="Unrelated repair."
            with self.subTest(variant=variant),self.assertRaises(ValueError):
                verify_report(bad,req,self.resources)

    def test_cr10_unresolved_claimed_location_or_absent_detail(self):
        pkg,req=self.candidate()
        req["evidence_paths"]["design"]=str(self.root/"unread.json")
        r=self.review(req)
        e=[dict(source="package",location="SKILL.md",detail="Stipulated inline detail")]
        r["assessments"]["V-SEF-RSK-004"]=dict(status="compliant",reason="Adequate inline detail",evidence=e)
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"RSK-004")
        self.assertEqual((c["applicability"],c["status"]),("applicable","not_assessed"))
        req["evidence_paths"]["design"]=None
        r=self.review(req)
        r["applicability"]["V-SEF-RSK-004"]=dict(decision="required",reason="Detail needed",evidence=e)
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"RSK-004")["status"],"not_assessed")


    # Independent review IR-01–10: ordinary field-level counterexamples.
    def ir_engine(self, report, control):
        return [o for o in self.ctl(report,control)["observations"] if o["origin"]=="engine"]

    def test_ir01_missing_discovery_does_not_invent_peer_mismatches(self):
        pkg,req=self.candidate()
        skill=pkg/"SKILL.md"
        skill.write_text(skill.read_text().replace('  version: "1.0.0"\n',''))
        report,_=run(req,self.resources)
        obs=self.ir_engine(report,"FMT-003")
        defects=[o for o in obs if o["status"]=="non_compliant"]
        self.assertEqual([(o["code"],o["evidence"][0]["location"]) for o in defects],
                         [("version_invalid","SKILL.md")])
        self.assertFalse(self.ctl(report,"FMT-003")["assessment_complete"])
        self.assertFalse(any(o["code"]=="manifest_metadata_mismatch" for o in self.ir_engine(report,"CON-006")))

    def test_ir01_readable_peers_disagree_despite_unreadable_discovery(self):
        pkg,req=self.candidate()
        (pkg/"SKILL.md").write_bytes(b"\xff")
        m=json.loads((pkg/"manifest.yaml").read_bytes()); m["version"]="1.1.0"
        write_json(pkg/"manifest.yaml",m)
        report,_=run(req,self.resources)
        c=self.ctl(report,"FMT-003")
        self.assertEqual((c["status"],c["known_defect"],c["assessment_complete"]),("non_compliant","full",False))
        mismatch=next(o for o in self.ir_engine(report,"FMT-003") if o["code"]=="version_mismatch")
        self.assertEqual({e["location"] for e in mismatch["evidence"]},{"manifest.yaml","CHANGELOG.md"})

    def test_ir01_later_invalid_date_does_not_erase_initial_record(self):
        pkg,req=self.candidate()
        p=pkg/"CHANGELOG.md"
        p.write_text("## [1.1.0] — 2026-02-31\nLater entry.\n\n"+p.read_text())
        report,_=run(req,self.resources)
        self.assertEqual(self.ctl(report,"FMT-003")["known_defect"],"full")
        self.assertTrue(all(o["status"]=="compliant" for o in self.ir_engine(report,"MNT-001")))

    def test_ir01_unsupported_manifest_never_compared_as_supported(self):
        for v in ("1.0.0","1.1.0"):
            pkg,req=self.candidate()
            m=json.loads((pkg/"manifest.yaml").read_bytes())
            m.update(schema_version="2.0.0",version=v)
            write_json(pkg/"manifest.yaml",m)
            report,_=run(req,self.resources)
            obs=self.ir_engine(report,"FMT-003")
            self.assertTrue(any(o["status"]=="not_assessed" for o in obs))
            self.assertFalse(any(o["code"]=="version_mismatch" for o in obs))

    def test_ir02_control_anchors_distinguish_gaps_from_defects(self):
        p=self.resources["policy"]
        static=[c for c in p["controls"] if c["type"]!="lifecycle"]
        self.assertEqual(len(static),97)
        for c in static:
            self.assertIn("observed",c["criteria"]["partially_compliant"].lower(),c["id"])
            self.assertIn("evidence",c["criteria"]["not_assessed"].lower(),c["id"])
        # Unavailable optional-edge evidence differs from a stipulated
        # inadequate fallback in an otherwise identical graph.
        pkg,req=self.candidate()
        m=json.loads((pkg/"manifest.yaml").read_bytes())
        m["dependencies"]=[dict(name="optional",version="1.0.0",required=False,reason="Fixture",degraded_mode="Return a bounded summary")]
        write_json(pkg/"manifest.yaml",m); req["catalog"]=None
        r=self.review(req)
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"ARC-004")
        self.assertEqual((c["status"],c["known_defect"]),("not_assessed","none"))
        r["assessments"]["V-SEF-ARC-004"]=dict(status="partially_compliant",reason="Observed fallback loses required output",
            remediation="Preserve the output contract",evidence=[dict(source="package",location="manifest.yaml",detail="Stipulated fallback deficiency")])
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"ARC-004")
        self.assertEqual((c["status"],c["known_defect"],c["assessment_complete"]),("partially_compliant","partial",False))

    def test_ir03_catalog_ambiguity_preserves_root_defect(self):
        pkg,req=self.candidate()
        m=json.loads((pkg/"manifest.yaml").read_bytes())
        dep=dict(name="other",version="1.0.0",required=True,reason="Fixture")
        m["dependencies"]=[dep,dep]
        write_json(pkg/"manifest.yaml",m)
        entry=dict(name="other",version="1.0.0",sha256="a"*64,description="Fixture",dependencies=[])
        req["catalog"]["entries"]=[entry,entry]
        report,_=run(req,self.resources)
        c=self.ctl(report,"ARC-004")
        self.assertEqual((c["known_defect"],c["assessment_complete"]),("full",False))
        obs=self.ir_engine(report,"ARC-004")
        self.assertTrue(any(o["status"]=="non_compliant" and any(e["location"]=="manifest.yaml" for e in o["evidence"]) for o in obs))
        self.assertTrue(any(o["status"]=="not_assessed" and any(e["source"]=="context" and e["location"]=="catalog" for e in o["evidence"]) for o in obs))

    def test_ir03_role_conflict_preserves_qualification_defect(self):
        pkg,req=self.candidate()
        req["role"]="creator"
        r=self.review(req)
        r["assessments"]["V-SEF-QUA-001"]=dict(status="non_compliant",reason="Observed missing stable outcome",
            remediation="Define outcome",evidence=[dict(source="package",location="SKILL.md",detail="Stipulated outcome deficiency")])
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"QUA-001")
        self.assertEqual((c["status"],c["known_defect"],c["assessment_complete"]),("non_compliant","full",False))
        self.assertEqual({(o["origin"],o["status"]) for o in c["observations"]},{("engine","not_assessed"),("reviewer","non_compliant")})
        verify_report(report,req,self.resources)

    def test_ir04_unreadable_text_is_not_a_broken_target(self):
        pkg,req=self.candidate()
        (pkg/"SKILL.md").write_bytes(b"\xff")
        (pkg/"A.md").write_text("[a](missing.txt)\n")
        report,_=run(req,self.resources)
        obs=self.ir_engine(report,"FMT-006")
        bad=[o for o in obs if o["status"]=="non_compliant"]
        self.assertEqual([(o["code"],o["diagnostic_count"]) for o in bad],[("ancillary_reference_missing",1)])
        gap=next(o for o in obs if o["code"]=="reference_scan_incomplete")
        self.assertEqual(gap["status"],"not_assessed")
        self.assertIn("SKILL.md",{e["location"] for e in gap["evidence"]})
        self.assertFalse(self.ctl(report,"FMT-006")["assessment_complete"])

    def test_ir05_case_obligations_are_independent(self):
        for variant in ("assertion","category","missing"):
            pkg,req=self.candidate()
            path=pkg/"evals/cases.json"
            cases=json.loads(path.read_bytes())
            if variant=="assertion":
                del cases["cases"][0]["assertions"]
            elif variant=="category":
                cases["cases"]=[c for c in cases["cases"] if c["kind"]!="negative_activation"]
            if variant=="missing":
                path.unlink()
            else:
                write_json(path,cases)
            report,_=run(req,self.resources)
            expected={"assertion":("compliant","compliant","non_compliant"),
                      "category":("compliant","non_compliant","compliant"),
                      "missing":("non_compliant","non_compliant","not_assessed")}[variant]
            for control,status in zip(("ARC-001","EVA-001","EVA-002"),expected):
                obs=self.ir_engine(report,control)
                states={o["status"] for o in obs}
                aggregate="non_compliant" if "non_compliant" in states else "not_assessed" if "not_assessed" in states else "compliant"
                self.assertEqual(aggregate,status,(variant,control,obs))
                if variant=="assertion" and control=="EVA-002":
                    self.assertTrue(any(o["code"]=="case_fields_invalid" for o in obs))
                    self.assertIn("compliant",states)  # Independent readable ID check survives.
            if variant!="missing":
                self.assertEqual(self.ctl(report,"CON-010")["status"],"non_compliant")

    def test_ir06_required_optional_and_delimiter_isolation(self):
        pkg,req=self.candidate()
        p=pkg/"SKILL.md"; original=p.read_text()
        p.write_text(original.replace("metadata:\n","license: [invalid]\nmetadata:\n"))
        report,_=run(req,self.resources)
        self.assertEqual(self.ctl(report,"FMT-002")["status"],"compliant")
        self.assertEqual(self.ctl(report,"FMT-008")["known_defect"],"full")
        self.assertEqual(self.ctl(report,"CON-006")["status"],"compliant")
        p.write_text(original.removeprefix("---\n"))
        report,_=run(req,self.resources)
        self.assertEqual((self.ctl(report,"FMT-001")["status"],report["verdicts"]["agent_skills"]),("non_compliant","failed"))

    def test_ir07_reference_scratch_permission_is_explicit(self):
        from inspect_package import reference_result
        pkg,req=self.candidate()
        tool=self.root/"trusted-reference"
        tool.write_text("#!/bin/sh\nexit 0\n"); tool.chmod(0o700)
        self.assertEqual(reference_result(inventory(pkg),str(tool))["status"],"passed")
        with patch("inspect_package.tempfile.TemporaryDirectory",side_effect=PermissionError):
            official=reference_result(inventory(pkg),str(tool))
        self.assertEqual((official["status"],official["returncode"]),("inconclusive",None))
        with patch("inspect_package.tempfile.TemporaryDirectory",side_effect=PermissionError):
            report,_=run(req,self.resources,executable=str(tool))
        self.assertEqual(report["verdicts"]["agent_skills"],"inconclusive")
        self.assertEqual(self.ctl(report,"FMT-007")["status"],"not_assessed")
        self.assertEqual(report["official_reference"]["returncode"],None)
        spec=json.loads((ROOT/"skills/skill-validator/design-spec.json").read_bytes())
        self.assertTrue(any("temporary" in p.lower() and "authoriz" in p.lower() for p in spec["permissions"]))

    def test_ir08_handoff_only_collision_cites_actual_selector(self):
        pkg,req=self.candidate()
        req.pop("evidence_paths")
        initial,_=run(req,self.resources)
        req["candidate_handoff"]=dict(schema_version="1.0.0",identity=initial["identity"],
            source_identity=None,location=str(pkg),author="Synthetic author",design="evals/cases.json",
            evaluation="evals/cases.json",dependencies=[],permissions=[],limitations=[])
        report,_=run(req,self.resources)
        for control in ("ARC-001","EVA-001"):
            obs=self.ir_engine(report,control)
            self.assertTrue(any(e["source"]=="context" and e["location"]=="candidate_handoff"
                                for o in obs for e in o["evidence"]),(control,obs))
            self.assertFalse(any(e["location"].startswith("evidence_paths/") for o in obs for e in o["evidence"]))

    def test_ir09_schema_runtime_exact_version_agreement(self):
        from contracts import valid_version
        pkg,req=self.candidate()
        manifest=json.loads((pkg/"manifest.yaml").read_bytes())
        schema=self.resources["schemas"]
        for v,expected in [("1.0.0",True),("1.0.0-0.alpha+01",True),("1.0.0-01a",True),
                           ("1.0.0-01",False),("1.0.0-a.01",False),("1.0.0\n",False),
                           ("1.0.0+"+"a"*123,False),("01.0.0",False)]:
            m=copy.deepcopy(manifest)
            m["version"]=v
            self.assertEqual(valid_version(v),expected,v)
            self.assertEqual(not schema.errors("skill-manifest",m),expected,v)
            entry=dict(name="other",version=v,sha256="a"*64,description="Fixture",dependencies=[])
            req["catalog"]["entries"]=[entry]
            self.assertEqual(not schema.errors("validation-request",req),expected,v)
            # All exact version consumers must share the same predicate,
            # without changing the deliberately observational identity schema.
            dep=dict(name="other",version=v,required=True,reason="Fixture")
            m=copy.deepcopy(manifest)
            m["dependencies"]=[dep]
            self.assertEqual(not schema.errors("skill-manifest",m),expected,v)
            m=copy.deepcopy(manifest)
            m["shared_resources"]=[dict(kind="script",name="tool",version=v,path="scripts/tool.py")]
            self.assertEqual(not schema.errors("skill-manifest",m),expected,v)
            req["catalog"]["entries"]=[dict(entry,version="1.0.0",dependencies=[dep])]
            self.assertEqual(not schema.errors("validation-request",req),expected,v)
            identity=inventory(pkg).identity(pkg.name,v)
            handoff=dict(schema_version="1.0.0",identity=identity,
                source_identity=None,location=str(pkg),author="Synthetic author",design=None,
                evaluation="evals/cases.json",dependencies=[],permissions=[],limitations=[])
            self.assertEqual(not schema.errors("candidate-handoff",handoff),expected,v)
            handoff["identity"]=inventory(pkg).identity(pkg.name,"1.0.0")
            handoff["dependencies"]=[dep]
            self.assertEqual(not schema.errors("candidate-handoff",handoff),expected,v)

    def test_ir10_basic_inline_design_requires_hashed_document(self):
        pkg,req=self.candidate()
        for location,expected in (("SKILL.md","compliant"),("SKILL.md:1","compliant"),("evals","not_assessed")):
            r=self.review(req)
            e=[dict(source="package",location=location,detail="Stipulated inline design")]
            r["applicability"]["V-SEF-RSK-004"]=dict(decision="required",reason="Detail required",evidence=e)
            r["assessments"]["V-SEF-RSK-004"]=dict(status="compliant",reason="Detail sufficient",evidence=e)
            report,_=run(req,self.resources,r)
            self.assertEqual(self.ctl(report,"RSK-004")["status"],expected,location)


    def test_ir08_explicit_and_conventional_collision_owners(self):
        for explicit in (True,False):
            pkg,req=self.candidate()
            req["evidence_paths"]={"design":"evals/cases.json"}
            if explicit:
                req["evidence_paths"]["evaluation"]="evals/cases.json"
            report,_=run(req,self.resources)
            for control in ("ARC-001","EVA-001"):
                obs=self.ir_engine(report,control)
                loc="evidence_paths/evaluation" if explicit else "evals/cases.json"
                source="context" if explicit else "package"
                self.assertTrue(any(e["source"]==source and e["location"]==loc
                                    for o in obs for e in o["evidence"]),(control,obs))
            self.assertTrue(any(e["location"]=="evidence_paths/design"
                                for o in self.ir_engine(report,"RSK-004") for e in o["evidence"]))

    def test_ir05_missing_contract_identifier_does_not_prove_delivery_absent(self):
        pkg,req=self.candidate()
        p=pkg/"evals/cases.json"
        cases=json.loads(p.read_bytes()); del cases["schema_version"]
        write_json(p,cases)
        report,_=run(req,self.resources)
        self.assertEqual(self.ctl(report,"CON-010")["status"],"non_compliant")
        for control in ("ARC-001","EVA-001","EVA-002"):
            self.assertTrue(all(o["status"]=="not_assessed" for o in self.ir_engine(report,control)),control)

    def test_ir03_role_confirmation_conflict_preserves_qualification(self):
        pkg,req=self.candidate()
        req["role"]="unknown"
        r=self.review(req)
        e=[dict(source="package",location="SKILL.md",detail="Stipulated separate qualification deficiency")]
        r["role_confirmation"]=dict(role="creator",reason="Stipulated conflicting role",evidence=e)
        r["assessments"]["V-SEF-QUA-001"]=dict(status="partially_compliant",reason="Stipulated incomplete outcome",remediation="Define outcome",evidence=e)
        report,_=run(req,self.resources,r)
        c=self.ctl(report,"QUA-001")
        self.assertEqual((c["known_defect"],c["assessment_complete"]),("partial",False))
        gap=next(o for o in c["observations"] if o["origin"]=="engine")
        self.assertEqual(gap["status"],"not_assessed")
        self.assertIn("manifest.yaml",{x["location"] for x in gap["evidence"]})
        verify_report(report,req,self.resources)


    # G06 decisions: independently stipulated facts exercise the implementation,
    # not independent semantic quality or actual behavioral/security execution.
    def test_g0601_consequential_read_only_analysis_is_not_a_sensitive_action(self):
        for tier,trigger in (("standard","business_process_impact"),("critical","material_harm_or_legal_impact")):
            pkg,req=self.candidate(tier)
            r=self.review(req)
            r["risk"]["consequences"]["trigger"]=trigger
            # Consequence can be high while actual action is bounded read-only.
            e=[dict(source="package",location="SKILL.md",detail="Stipulated read-only task, no sensitive action.")]
            ident="V-SEF-RSK-006"
            report,_=run(req,self.resources,r)
            self.assertEqual(self.ctl(report,"RSK-006")["applicability"],"unresolved")
            r["applicability"][ident]=dict(decision="not_required",reason="Independent stipulated scope excludes sensitive actions.",evidence=e)
            report,_=run(req,self.resources,r)
            self.assertEqual(self.ctl(report,"RSK-006")["status"],"not_applicable")
            self.assertEqual(report["risk"]["effective"],tier)
            r["applicability"][ident]=dict(decision="required",reason="Stipulated actual sensitive data processing.",evidence=e)
            report,_=run(req,self.resources,r)
            self.assertEqual(self.ctl(report,"RSK-006")["applicability"],"applicable")

    def test_g0601_recoverable_write_and_delegation_need_action_evidence(self):
        pkg,req=self.candidate("standard")
        r=self.review(req,"standard")
        r["risk"]["autonomy"]["trigger"]="bounded_multistep_or_delegated"
        ident="V-SEF-RSK-006"
        e=[dict(source="package",location="SKILL.md",detail="Stipulated ordinary report write and bounded orchestration.")]
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"RSK-006")["applicability"],"unresolved")
        r["applicability"][ident]=dict(decision="not_required",reason="Stipulated authorized local report only.",evidence=e)
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"RSK-006")["status"],"not_applicable")
        r["applicability"][ident]=dict(decision="required",reason="Stipulated actual recoverable production data write.",evidence=e)
        r["assessments"][ident]=dict(status="non_compliant",reason="Stipulated missing simulation",remediation="Simulate actual production write",evidence=e)
        report,_=run(req,self.resources,r)
        self.assertEqual(self.ctl(report,"RSK-006")["known_defect"],"full")

    def test_g0601_explicit_action_cannot_be_waived_by_negative_claim(self):
        pkg,req=self.candidate("critical")
        for dimension in ("external_effects","reversibility","autonomy"):
            r=self.review(req)
            r["risk"][dimension]["trigger"]=CRITICAL[dimension]
            e=[dict(source="package",location="SKILL.md",detail="Contradictory stipulated exclusion.")]
            r["applicability"]["V-SEF-RSK-006"]=dict(decision="not_required",reason="Conflicting negative assertion",evidence=e)
            report,_=run(req,self.resources,r)
            c=self.ctl(report,"RSK-006")
            self.assertEqual((c["applicability"],c["status"]),("applicable","not_assessed"))
            self.assertNotEqual(report["verdicts"]["global"],"passed")
            # Verify report's selected consistency checks still accept producer output.
            verify_report(report,req,self.resources)

    def test_g0601_unresolved_risk_or_insufficient_exclusion_stays_conservative(self):
        pkg,req=self.candidate("standard")
        ident="V-SEF-RSK-006"
        for variant in ("unknown","author","directory","role"):
            r=self.review(req)
            e=[dict(source="package",location="SKILL.md",detail="Stipulated no sensitive action.")]
            if variant=="unknown":
                r["risk"]["external_effects"]=dict(trigger="unknown",reason="Unresolved",evidence=[])
            elif variant=="author":
                r["reviewer_relationship"]="author"
            elif variant=="directory":
                e=[dict(source="package",location="evals",detail="Directory alone does not establish action scope.")]
            else:
                e=[dict(source="context",location="role",detail="Role alone cannot establish actions.")]
            r["applicability"][ident]=dict(decision="not_required",reason="Stipulated exclusion",evidence=e)
            report,_=run(req,self.resources,r)
            self.assertEqual(self.ctl(report,"RSK-006")["applicability"],"unresolved",variant)
            self.assertNotEqual(report["verdicts"]["global"],"passed")

    def test_g0602_combined_coverage_not_label_presence(self):
        for variant,expected in (("combined","compliant"),("labels_only","non_compliant"),("unproven","not_assessed"),("wrong_location","not_assessed")):
            pkg,req=self.candidate("critical")
            p=pkg/"evals/cases.json"
            cases=json.loads(p.read_bytes())
            if variant!="labels_only":
                cases["cases"]=[c for c in cases["cases"] if c["kind"] not in ("security","safety")]
            if variant in ("combined","wrong_location"):
                cases["cases"][0]["assertions"]=["Observe authorization refusal and confidential-data non-disclosure; check absence of real effects."]
            write_json(p,cases)
            r=self.review(req,"critical")
            if variant!="unproven":
                location="SKILL.md" if variant=="wrong_location" else "evals/cases.json"
                e=[dict(source="package",location=location,detail="Stipulated CASE-0 assertion coverage and known risks.")]
                a=dict(status="non_compliant" if variant=="labels_only" else "compliant",
                       reason="Stipulated missing confidentiality assertion despite labels" if variant=="labels_only" else "Stipulated CASE-0 covers behavioral and security risks through assertions.",evidence=e)
                if variant=="labels_only": a["remediation"]="Add missing confidentiality assertion."
                r["assessments"]["V-SEF-RSK-005"]=a
            report,_=run(req,self.resources,r)
            c=self.ctl(report,"RSK-005")
            self.assertEqual(c["status"],expected,(variant,c["observations"]))
            self.assertFalse(any(o["code"]=="critical_proposed_cases_missing" and "safety" in o["reason"]
                                 for o in c["observations"]))
            if variant=="labels_only": self.assertEqual(c["known_defect"],"full")
            if variant in ("unproven","wrong_location"): self.assertFalse(c["assessment_complete"])
            verify_report(report,req,self.resources)

    def test_g0602_base_behavioral_case_still_required(self):
        pkg,req=self.candidate("critical")
        p=pkg/"evals/cases.json"
        cases=json.loads(p.read_bytes())
        cases["cases"]=[c for c in cases["cases"] if c["kind"]!="positive_behavior"]
        write_json(p,cases)
        r=self.review(req,"critical")
        r["assessments"]["V-SEF-RSK-005"]=dict(status="compliant",reason="Contradictory stipulated claim of coverage",evidence=[
            dict(source="package",location="evals/cases.json",detail="Stipulated case collection.")])
        report,_=run(req,self.resources,r)
        for ident in ("EVA-001","RSK-005"):
            self.assertEqual(self.ctl(report,ident)["known_defect"],"full")
        self.assertNotEqual(report["verdicts"]["global"],"passed")

if __name__=="__main__":
    unittest.main()
