"""Typed source records and explicit, dimension-preserving unit normalization."""

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictRecord(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


# Factors convert the original unit to the canonical unit of the same dimension.
# No conversion between flux, concentration, percent, and biomass is implied.
UNITS = {
    'mg/L': ('mg/L', 1.0),
    'g/L': ('mg/L', 1000.0),
    'ug/L': ('mg/L', 0.001),
    'umol/L': ('umol/L', 1.0),
    'micromolar': ('umol/L', 1.0),
    'µM': ('umol/L', 1.0),
    'mM': ('umol/L', 1000.0),
    'h': ('h', 1.0),
    'min': ('h', 1.0 / 60.0),
    'mmol/gDW/h': ('mmol/gDW/h', 1.0),
    '1/h': ('1/h', 1.0),
    'AU/h': ('AU/h', 1.0),
}


class Quantity(StrictRecord):
    original_value: float
    original_unit: str
    standardized_value: float
    standardized_unit: str
    conversion_factor: float

    @model_validator(mode='after')
    def verify_conversion(self):
        if self.original_unit not in UNITS:
            raise ValueError(f'Unsupported unit: {self.original_unit}')
        unit, factor = UNITS[self.original_unit]
        if (self.standardized_unit != unit or self.conversion_factor != factor
                or not math.isclose(self.standardized_value, self.original_value * factor, rel_tol=1e-12, abs_tol=0.0)):
            raise ValueError('Quantity conversion does not match its original unit and value')
        return self

    @classmethod
    def from_original(cls, value, unit):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError('A measured quantity must have a finite numeric value')
        if unit not in UNITS:
            raise ValueError(f'Unsupported unit: {unit}')
        normalized, factor = UNITS[unit]
        return cls(original_value=float(value), original_unit=unit, standardized_value=float(value) * factor,
                   standardized_unit=normalized, conversion_factor=factor)


class Organism(StrictRecord):
    scientific_name: str
    taxon_id: int = Field(gt=0)
    strain: str | None
    assembly_accession: str | None
    parent_reference_strain: str | None
    parent_reference_taxon_id: int | None = Field(default=None, gt=0)
    parent_reference_assembly: str | None
    identity_evidence: str


class Product(StrictRecord):
    original_name: str
    namespace: str
    identifier: str
    identity_scope: str
    reference: str


class ReportedCondition(StrictRecord):
    name: str
    value: str | float | int | None
    unit: str | None
    interpretation: str


class StudyContext(StrictRecord):
    study_id: str
    paper_doi: str
    dataset_doi: str
    organism: Organism
    genetic_context: list[str]
    medium: str
    conditions: list[ReportedCondition]
    product: Product
    prediction_moment: str
    license: str


class Provenance(StrictRecord):
    source_file: str
    source_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    source_sheet: str
    source_row: int = Field(gt=0)
    source_doi: str
    source_version: int = Field(gt=0)


class Outcome(StrictRecord):
    outcome_type: Literal['assay_concentration', 'growth_rate', 'metabolic_flux', 'reporter_slope']
    measurement_kind: Literal['measured', 'estimated', 'simulated']
    quantity: Quantity
    measurement_time: Quantity | None
    time_basis: str | None
    measurement_basis: str

    @model_validator(mode='after')
    def verify_dimensions(self):
        expected = {'assay_concentration': 'mg/L', 'growth_rate': '1/h',
                    'metabolic_flux': 'mmol/gDW/h', 'reporter_slope': 'AU/h'}
        if self.quantity.standardized_unit != expected[self.outcome_type]:
            raise ValueError('Outcome unit is inconsistent with its outcome type')
        if self.outcome_type == 'assay_concentration' and self.quantity.original_value < 0:
            raise ValueError('Concentration cannot be negative')
        if self.measurement_time is not None and (self.measurement_time.standardized_unit != 'h'
                or self.measurement_time.original_value < 0 or not self.time_basis):
            raise ValueError('Measurement time must have an explicit, nonnegative time basis')
        return self


class ExperimentRecord(StrictRecord):
    schema_version: Literal[1] = 1
    record_id: str
    benchmark_id: str
    context: StudyContext
    design_id: str
    observation_id: str
    biological_replicate_id: str | None
    batch_id: str | None
    split: Literal['development', 'calibration', 'final_test']
    inputs: dict[str, Quantity]
    outcome: Outcome
    provenance: Provenance

