from credibility_risk import CredibilityCase, Level, assess_model_risk, assess_scope
print("NorthHarvest Biologics (fictional) - credibility and model risk demo")
for inf,con in [("low","low"),("medium","high"),("high","high")]:
    r=assess_model_risk(inf,con); print(f"risk influence={inf} consequence={con} score={r.score} band={r.band} evidence={r.evidence_tier}")
print("scope drafting_only in_scope=",assess_scope("drafting").in_scope)
s=assess_scope("investigation_evidence",affects_quality=True); print("scope investigation in_scope=",s.in_scope,"|",s.reason)
case=CredibilityCase("yield-trend helper",question="Which trains show unusual yield loss?",
    context="One of several evidence lines for a quality review; a qualified person decides.",
    influence=Level.MEDIUM,consequence=Level.HIGH,plan=("independent test set","sensitivity checks"),
    executed=True,results="Results documented.",deviations_discussed=True)
print("case risk:",case.risk().rationale)
print("adequacy:",case.determine_adequacy(["test report","data lineage","sensitivity","limitations","review record","change plan"]))
