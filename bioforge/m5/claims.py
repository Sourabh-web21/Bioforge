"""Cited, structured fact judgments with mandatory abstention outside scope."""

import math

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .evidence import corpus


class Claim(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)
    subject: str = Field(min_length=1, max_length=100)
    predicate: str = Field(min_length=1, max_length=100)
    value: str | bool | int | float
    citations: list[str] = Field(min_length=1, max_length=10)

    @field_validator('value')
    @classmethod
    def bounded_value(cls, value):
        if isinstance(value, str) and not 0 < len(value) <= 300:
            raise ValueError('Claim strings must contain 1-300 characters')
        if type(value) in (int, float):
            try:
                valid = math.isfinite(value)
            except OverflowError:
                valid = False
            if not valid:
                raise ValueError('Claim numbers must be finite and float-representable')
        return value


def assess(payload):
    claim = Claim.model_validate(payload)
    evidence = corpus()
    by_id = {document['id']: document for document in evidence['documents']}
    if len(set(claim.citations)) != len(claim.citations):
        raise ValueError('Duplicate evidence citation')
    if any(identifier not in by_id for identifier in claim.citations):
        raise ValueError('Citation is not in the approved evidence corpus')
    matched = []
    for identifier in claim.citations:
        document = by_id[identifier]
        for fact in document['facts']:
            if (fact['subject'], fact['predicate']) == (claim.subject, claim.predicate):
                matched.append((document, fact))
    if not matched:
        label = 'insufficient_evidence'
    else:
        judgments = []
        for _, fact in matched:
            value = fact['value']
            if type(value) in (int, float) and type(claim.value) in (int, float):
                judgments.append(math.isclose(value, claim.value, abs_tol=1e-10, rel_tol=1e-10))
            else:
                judgments.append(type(value) is type(claim.value) and value == claim.value)
        label = 'supported' if all(judgments) else 'contradicted' if not any(judgments) else 'insufficient_evidence'
    return {'status': 'assessed', 'label': label, 'claim': claim.model_dump(),
            'matched_evidence': [{'id': document['id'], 'fact': fact, 'sources': document['sources'],
                                  'locator': document['locator'], 'semantic_scope': document['semantic_scope']}
                                 for document, fact in matched],
            'corpus_sha256': evidence['corpus_sha256'],
            'scope': 'Bounded cited source/model fact comparison. Unknowns abstain; model assumptions are not experimental observations. No free-text or general biological entailment claim.'}
