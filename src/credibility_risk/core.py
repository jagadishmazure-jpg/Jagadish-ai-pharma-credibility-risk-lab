"""Credibility framework and model-risk logic for a fictional company.

NorthHarvest Biologics is fictional. Offline, deterministic, standard library only.
This is a learning model of a draft regulatory framework, not legal advice and
not a compliance determination for any real product or process.
"""
from dataclasses import dataclass, field
from enum import Enum

class Level(Enum):
    LOW=1; MEDIUM=2; HIGH=3
    @classmethod
    def parse(cls,v):
        if isinstance(v,cls): return v
        return cls[str(v).strip().upper()]

SEVEN_STEPS=("question_of_interest","context_of_use","model_risk","credibility_plan",
             "plan_execution","results_and_deviations","adequacy_determination")

@dataclass(frozen=True)
class RiskAssessment:
    influence:Level; consequence:Level; score:int; band:str; evidence_tier:str; rationale:str

def assess_model_risk(influence,consequence):
    """Risk grows with model influence x decision consequence."""
    i,c=Level.parse(influence),Level.parse(consequence)
    score=i.value*c.value
    if score<=2: band,tier="LOW","light"
    elif score<=4: band,tier="MEDIUM","standard"
    elif score<=6: band,tier="HIGH","extensive"
    else: band,tier="VERY_HIGH","most_extensive"
    return RiskAssessment(i,c,score,band,tier,
        f"influence={i.name} x consequence={c.name} -> {band}; evidence={tier}")

@dataclass(frozen=True)
class ScopeDecision:
    in_scope:bool; reason:str; conditions:tuple=()

def assess_scope(use_kind, affects_safety=False, affects_quality=False, affects_reliability=False):
    """Scope exclusions are conditional, never a label alone."""
    kind=str(use_kind).strip().lower()
    if kind=="drug_discovery":
        return ScopeDecision(False,"discovery use is outside this draft framework scope",
                             ("other applicable requirements still assessed separately",))
    if kind in ("operational_efficiency","internal_workflow","drafting","resource_allocation"):
        impacts=[n for n,v in (("patient_safety",affects_safety),("drug_quality",affects_quality),
                               ("result_reliability",affects_reliability)) if v]
        if impacts:
            return ScopeDecision(True,"operational label does not exclude a use affecting "+", ".join(impacts),
                                 ("assess actual intended use","assess CGMP/electronic-record/validation duties"))
        return ScopeDecision(False,"operational use with no safety, quality, or reliability effect",
                             ("re-assess if intended use changes",))
    if kind in ("regulatory_decision","manufacturing_condition","quality_record","investigation_evidence"):
        return ScopeDecision(True,"output supports a decision about safety, effectiveness, or quality",
                             ("apply the seven-step credibility framework",))
    return ScopeDecision(True,"unknown use kind: treat as in scope until assessed",
                         ("define question and context of use first",))

@dataclass
class CredibilityCase:
    name:str; question:str=""; context:str=""; influence:Level=Level.LOW; consequence:Level=Level.LOW
    plan:tuple=(); executed:bool=False; results:str=""; deviations_discussed:bool=False
    adequacy:str=""
    def missing_steps(self):
        done={"question_of_interest":bool(self.question.strip()),
              "context_of_use":bool(self.context.strip()),
              "model_risk":True,"credibility_plan":bool(self.plan),
              "plan_execution":self.executed,"results_and_deviations":bool(self.results.strip()) and self.deviations_discussed,
              "adequacy_determination":self.adequacy in ("adequate","not_adequate","adequate_with_limits")}
        return tuple(s for s in SEVEN_STEPS if not done[s])
    def risk(self): return assess_model_risk(self.influence,self.consequence)
    def evidence_sufficient(self,evidence_items):
        need={"light":2,"standard":4,"extensive":6,"most_extensive":8}[self.risk().evidence_tier]
        return len([e for e in evidence_items if str(e).strip()])>=need
    def determine_adequacy(self,evidence_items):
        missing=self.missing_steps()
        # adequacy step itself is what we are determining, so ignore it here
        missing=tuple(m for m in missing if m!="adequacy_determination")
        if missing: return ("not_adequate",f"missing steps: {', '.join(missing)}")
        if not self.evidence_sufficient(evidence_items):
            return ("not_adequate",f"evidence below {self.risk().evidence_tier} tier for {self.risk().band} risk")
        return ("adequate",f"all steps complete; evidence meets {self.risk().evidence_tier} tier")
