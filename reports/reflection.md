# B6 – Reflection

## 1. Key Learnings

This project helped me understand how prompt engineering, structured output schemas and automated evaluation work together in an enterprise GenAI application. I learned that writing a prompt is not sufficient to ensure reliable output. Prompts must be supported by schema validation, business-rule checks and systematic testing.

## 2. Prompt Engineering Improvements

The comparison between Incident Extractor v1.0.0 and v2.0.0 demonstrated the impact of detailed prompt instructions. With Qwen 2.5 7B, structured field accuracy increased from 55.56% to 100%, while first-pass schema validity increased from 0% to 83.33% across six test cases.

This showed that clearer instructions and output requirements can significantly improve structured extraction.

## 3. Model Comparison

The three models demonstrated different strengths.

- Qwen 2.5 7B provided a good balance between structured accuracy, latency and token consumption.
- DeepSeek R1 7B generated substantially more output tokens and had higher latency in this evaluation.
- GPT-OSS 20B achieved 100% structured field accuracy and 90% first-pass schema validity, but had higher latency.

The results showed that model selection should consider reliability, performance and operational requirements rather than accuracy alone.

## 4. Schema Validation and Error Handling

Pydantic validation helped identify invalid model outputs. The automatic repair mechanism improved final schema validity, although repair did not succeed for every DeepSeek case.

I also learned that schema-valid output does not necessarily mean business-rule correctness. Logical consistency checks must be implemented separately from structural validation.

## 5. Limitations

The evaluation used a synthetic dataset of 20 enterprise incident cases. Although it included different difficulty levels and adversarial examples, it cannot represent every real-world incident scenario.

Exact JSON matching was too restrictive for evaluating natural-language fields. Structured field accuracy provided a more useful measure, but free-text fields still require human or rubric-based assessment.

The experiments were also performed using local Ollama models on the available hardware, so latency results may differ on production infrastructure.

## 6. Future Improvements

In future iterations, I would expand the golden dataset, introduce stronger deterministic business-rule validation, implement rubric-based evaluation for free-text outputs, and test the system using a larger variety of incident scenarios.

I would also investigate task-specific model selection and optimise latency while maintaining output reliability.

Overall, this project improved my understanding of building, validating and evaluating reliable GenAI systems for enterprise applications.