# Ridgeline Quote Desk

**AI-powered RFQ extraction, product matching, and quotation preparation pipeline.**

Ridgeline Quote Desk is a Python-based proof of concept that automates the processing of industrial Request for Quotation (RFQ) documents.

It uses Google Gemini to extract requested products from different document formats, validates extracted information, matches products against internal catalogs and competitor cross-reference data, and generates structured JSON outputs for downstream quotation workflows.

The development strategy prioritized a functional end-to-end implementation and deployment readiness over unnecessary architectural complexity.

## Repository

**GitHub:** https://github.com/enriquehugo20/idgeline-quote-desk-data-pack-V1

## How to Run

### Requirements

- Python 3.10+
- Google AI Studio API key
- Git

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
```

The API key is loaded through environment variables and must never be committed to version control.

### 3. Run the pipeline

```bash
python -m src.pipeline
```

The pipeline processes the RFQ documents in the `rfqs/` directory and generates one structured JSON output per document in `outputs/`.

### 4. Evaluate the results

```bash
python evaluation/evaluate.py
```

Evaluation results are saved to `evaluation/results.json`.

## Approach

### 1. Multi-format document ingestion

The solution processes different RFQ input formats:

- TXT: email requests and forwarded messages.
- PDF: customer RFQ documents.
- XLSX: spreadsheet-based requests.
- PNG/JPG: handwritten or scanned requests.

### 2. AI-powered extraction

Google Gemini is used to identify structured information, including:

- Customer identification.
- Original product descriptions.
- Requested quantities.
- Units of measure.
- Product and competitor part numbers.
- Ambiguous or incomplete order information.

The extraction prompt emphasizes preserving the original request and avoiding fabricated quantities, product references, prices, or inventory information.

### 3. Validation and normalization

Extracted data is validated before product matching.

The validation layer identifies missing quantities, unknown units, ambiguous descriptions, and other conditions requiring review.

### 4. Catalog-based product matching

The matching layer uses three reference datasets:

- `products.csv`: Ridgeline product catalog.
- `cross_reference.csv`: competitor-to-Ridgeline part number mappings.
- `customers.csv`: customer reference data.

The matching process prioritizes cross-reference and exact part-number information, with description similarity as a fallback.

Each line receives a matching method and confidence score. Uncertain results are flagged rather than automatically treated as confirmed matches.

### 5. Human review indicators

The pipeline generates `needs_review` indicators and flags for uncertain or incomplete results.

Examples include:

- Missing quantities or units.
- Ambiguous product descriptions.
- Products that cannot be confidently matched.
- Requests referring to previous orders that are not available in the supplied data.

The current implementation prepares review-ready outputs. A production workflow should require explicit human approval before a quotation is finalized or sent to a customer.

### 6. Structured outputs

Each RFQ produces a JSON file containing:

- RFQ identifier.
- Customer identifier.
- Extracted line items.
- Original descriptions.
- Quantities and units.
- Matched Ridgeline part numbers.
- Matching method and confidence.
- Human-review indicators and flags.

The output is designed to support integration with a quotation management system.

## Evaluation

The initial evaluation uses the provided answer keys for the first three RFQs.

**Initial evaluation results:**

| Metric | Result |
|---|---:|
| Extraction accuracy | 66.67% |
| Match precision | 91.67% |
| Match recall | 64.71% |
| Correct extraction fields | 38 / 57 |
| True-positive product matches | 11 |
| Predicted matches | 12 |
| Expected matches | 17 |

These results establish a measurable baseline rather than claiming production-level accuracy.

The initial results indicate promising matching precision, while extraction consistency and matching recall remain improvement areas.

The evaluation script compares extracted fields and product references against the supplied answer keys. The answer keys are used for evaluation, not as inputs to the extraction pipeline.

## Production

### Implementation priorities

The initial development prioritized deployment readiness and a functional end-to-end workflow.

The current solution demonstrates:

- Multi-format RFQ ingestion.
- AI-based structured extraction.
- Validation and product catalog matching.
- Confidence scoring and review flags.
- JSON output generation.
- Repeatable evaluation.
- Environment-based API configuration.

The architecture is intentionally lightweight so that improvements can be introduced incrementally.

### Proposed production architecture

```mermaid
flowchart TD
    A["Customer RFQ Documents"] --> B["Secure US Document Storage"]
    B --> C["Event-Driven Processing"]
    C --> D["AI Extraction Service"]
    D --> E["Validation and Product Matching"]
    E --> F{"Human Approval Required"}
    F -->|Review| G["Reviewer Interface"]
    G -->|Approved| H["Quotation Workflow"]
    F -->|Approved| H
    H --> I["Quotation System Integration"]
    C --> J["Monitoring and Audit Logs"]
    D --> J
    E --> J
    G --> J
```

This diagram represents a proposed production architecture, not the currently deployed infrastructure.

### 1. US data residency and security

Data residency is a core production requirement: customer RFQ documents, extracted information, processing, and storage must remain within the United States.

The production implementation should use appropriately configured US-region cloud services and an AI inference service with verified US data-processing and residency controls.

The current Google AI Studio prototype is used for development and evaluation. Its use should not be interpreted as a guarantee of US-only data residency. Before production, the inference integration must be migrated or configured using a service and contractual arrangement that meets the residency requirement.

Additional controls:

- Encryption at rest and in transit.
- IAM least-privilege access.
- Secrets management.
- Audit logging.
- Retention and deletion policies.
- Customer data isolation.

### 2. Human approval workflow

Introduce an explicit review and approval stage before quotations are finalized.

Proposed workflow:

1. AI extracts and matches RFQ line items.
2. Validation identifies uncertain fields and matches.
3. A reviewer inspects flagged items.
4. The reviewer approves or corrects the extracted information.
5. Only approved data proceeds to quotation generation.

This ensures AI-assisted extraction does not independently authorize commercial commitments.

### 3. CI/CD with GitHub Actions

Implement GitHub Actions to automate the software delivery lifecycle.

Planned pipeline:

- Python dependency installation.
- Code quality and automated tests.
- Secret and configuration checks.
- Evaluation regression checks.
- Build and deployment validation.
- Controlled deployment after approval.

Production deployment should require an explicit approval gate, with environment-specific credentials and protected GitHub environments.

### 4. Reliability and observability

Planned improvements:

- Structured application logs.
- Error categorization and retry handling.
- Processing status and execution tracking.
- Extraction and matching performance monitoring.
- Alerts for failed or incomplete RFQs.
- Idempotent processing to avoid duplicate work.

### 5. Scalable deployment

As usage grows, introduce cloud-native components where justified by operational requirements:

- Secure document storage.
- Event-driven processing.
- Managed execution infrastructure.
- Persistent processing and approval state.
- API integration with existing quotation systems.

The final architecture should be selected based on expected workload, security requirements, operational cost, and integration needs.

### Two-week implementation roadmap

| Period | Focus | Expected outcome |
|---|---|---|
| Week 1 | Security, US-region infrastructure, CI/CD foundation | Controlled and repeatable deployment |
| Week 2 | Human approval workflow, monitoring, integration testing | Production-oriented quotation workflow |

### Current scope and limitations

This repository is a proof of concept, not a fully validated commercial quotation platform.

- Initial evaluation covers three RFQs with supplied answer keys.
- The remaining RFQs are processed but do not have equivalent ground-truth evaluation data.
- Description similarity scores are not calibrated probabilities.
- Human approval is required for uncertain commercial information.
- US data residency must be verified in the production infrastructure and AI service configuration.
- Production integrations, automated deployment, and a reviewer interface remain future implementation work.

**License:** Provided for technical demonstration and evaluation purposes.