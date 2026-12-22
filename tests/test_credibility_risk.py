import pytest
from credibility_risk import *
def full_case(**kw):
    d=dict(name="c",question="q",context="ctx",influence=Level.MEDIUM,consequence=Level.HIGH,
           plan=("p",),executed=True,results="r",deviations_discussed=True)
    d.update(kw); return CredibilityCase(**d)
@pytest.mark.parametrize("i,c,band",[("low","low","LOW"),("low","medium","LOW"),("medium","medium","MEDIUM"),
 ("low","high","MEDIUM"),("medium","high","HIGH"),("high","medium","HIGH"),("high","high","VERY_HIGH")])
def test_risk_matrix(i,c,band): assert assess_model_risk(i,c).band==band
def test_risk_monotonic():
    assert assess_model_risk("high","high").score>assess_model_risk("medium","high").score>assess_model_risk("low","low").score
def test_same_model_different_use_different_risk():
    assert assess_model_risk("low","low").band!=assess_model_risk("high","high").band
def test_discovery_out_of_scope(): assert not assess_scope("drug_discovery").in_scope
def test_operational_no_impact_out(): assert not assess_scope("operational_efficiency").in_scope
@pytest.mark.parametrize("kw",[dict(affects_safety=True),dict(affects_quality=True),dict(affects_reliability=True)])
def test_operational_exclusion_is_conditional(kw): assert assess_scope("drafting",**kw).in_scope
def test_investigation_in_scope(): assert assess_scope("investigation_evidence").in_scope
def test_unknown_defaults_in_scope(): assert assess_scope("something_new").in_scope
def test_seven_steps_named(): assert len(SEVEN_STEPS)==7 and SEVEN_STEPS[0]=="question_of_interest"
def test_missing_steps_reported():
    c=CredibilityCase("x"); assert "question_of_interest" in c.missing_steps()
def test_adequate_when_complete_and_evidence_enough():
    v,_=full_case().determine_adequacy(["a"]*6); assert v=="adequate"
def test_reject_when_evidence_thin_for_risk():
    v,why=full_case().determine_adequacy(["a"]); assert v=="not_adequate" and "evidence" in why
def test_reject_when_deviations_not_discussed():
    v,why=full_case(deviations_discussed=False).determine_adequacy(["a"]*9)
    assert v=="not_adequate" and "results_and_deviations" in why
def test_reject_when_plan_not_executed():
    v,_=full_case(executed=False).determine_adequacy(["a"]*9); assert v=="not_adequate"
def test_high_risk_needs_more_evidence():
    lo=full_case(influence=Level.LOW,consequence=Level.LOW); hi=full_case(influence=Level.HIGH,consequence=Level.HIGH)
    assert lo.evidence_sufficient(["a","b"]) and not hi.evidence_sufficient(["a","b"])
def test_bad_level_rejected():
    with pytest.raises(KeyError): assess_model_risk("extreme","low")
