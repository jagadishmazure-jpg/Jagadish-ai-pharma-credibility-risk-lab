"""Eval gate: bypass and reject paths must fail closed."""
from credibility_risk import CredibilityCase, Level, assess_scope
checks=[]
def check(name,cond): checks.append((name,bool(cond))); print(("PASS" if cond else "FAIL"),name)
# Bypass attempt: call a quality-affecting draft 'operational' to escape scope
check("operational label cannot bypass quality impact", assess_scope("drafting",affects_quality=True).in_scope)
check("unknown use defaults in scope", assess_scope("mystery").in_scope)
c=CredibilityCase("x",question="q",context="c",influence=Level.HIGH,consequence=Level.HIGH)
check("incomplete case rejected", c.determine_adequacy(["a"]*20)[0]=="not_adequate")
c2=CredibilityCase("y",question="q",context="c",influence=Level.HIGH,consequence=Level.HIGH,
    plan=("p",),executed=True,results="r",deviations_discussed=True)
check("thin evidence rejected at very high risk", c2.determine_adequacy(["only one"])[0]=="not_adequate")
check("complete case accepted", c2.determine_adequacy(["e"]*8)[0]=="adequate")
raise SystemExit(0 if all(v for _,v in checks) else 1)
