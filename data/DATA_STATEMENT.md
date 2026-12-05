# Data Statement – Enterprise Incident Management Assistant

## 1. Dataset Source

The golden dataset contains 20 simulated enterprise IT incident cases created specifically for the Applied Generative AI assignment.

The dataset represents a software incident management workflow, including incident extraction, severity classification, business rule validation and root cause analysis.

## 2. Data Privacy

All incident descriptions and identifiers are synthetic. No real employee information, customer records, confidential company data or production incident logs are included.

## 3. Dataset Composition

The dataset contains:
- 6 Incident Extractor cases
- 6 Severity Classifier cases
- 5 Business Rule Validator cases
- 3 RCA Report Generator cases

It includes normal, difficult, edge and adversarial scenarios.

## 4. Validation

All 20 expected outputs were validated against their corresponding Pydantic v2 output schemas.

Validation result:
- Passed: 20
- Failed: 0
- Total: 20

## 5. Limitations

The dataset is relatively small and represents simulated business scenarios. Evaluation results should not be interpreted as proof of performance in a real production incident management environment.