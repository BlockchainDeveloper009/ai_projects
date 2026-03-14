# PyProjects Workspace Instructions

## Overview

This workspace contains multiple Python projects, with the primary focus on **Azure Function-based HTML Report Summarization**. The function analyzes test automation reports (Extent, Playwright) using Azure OpenAI and returns structured JSON summaries with risk scoring.

### Primary Projects
- **azure-function/**: HTML test report summarizer with modular handler architecture
- **QA.Automation.FoundryAI.POC/**: Test report analysis with failure classification  
- **mcp_server/**, **mcp_calculator_server/**: Model Context Protocol implementations
- **30-Days-Of-Python/**: Python learning materials
- **semantic-kernel-py-starter/**: Semantic Kernel integration examples

---

## Prerequisites & Environment Setup

### Required Tools
- **Python 3.10+**: Primary language
- **Azure Functions Core Tools**: `func` CLI for local development
- **Azure CLI**: For Azure resource access
- **PowerShell 5.1+**: Test scripting (Windows)
- **jq**: JSON processing in pipelines (optional but used in azure-pipelines.yml)

### Local Development Setup
```powershell
# Navigate to Azure Function project
cd c:\Users\hxkris\source\repos\PyProjects\azure-function

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies (always do this first)
pip install -r requirements.txt

# Verify local settings exist (with actual Azure credentials)
# File: local.settings.json (DO NOT COMMIT secrets)
```

---

## Build & Test Commands

### Azure Function Development

**Start local function runtime**
```powershell
cd c:\Users\hxkris\source\repos\PyProjects\azure-function
func start
# Endpoint: http://localhost:7071/api/summarize
```

**Test with unified test script** (recommended)
```powershell
# Test with Playwright sample report
.\test-unified.ps1 -ReportType "playwright-sample"

# Test with Extent sample report  
.\test-unified.ps1 -ReportType "extent-sample"

# Test with real HTML file
.\test-unified.ps1 -FilePath "path\to\report.html"

# Skip connection check for offline testing
.\test-unified.ps1 -ReportType "playwright-sample" -SkipConnectionCheck
```

**Other test scripts**
```powershell
# Advanced report testing (playwright, extent types)
.\test-advanced-reports.ps1 -ReportType extent

# Generic report testing
.\test-generic-report.ps1

# Debug mode
.\test-debug.ps1
```

### Python Testing (pytest)

```powershell
# Run all tests
pytest

# Run specific test file
pytest tests/test_calculator.py -v

# Run with coverage
pytest --cov=app tests/
```

---

## Project Architecture

### Azure Function Handler Pattern

The function uses a **modular handler architecture** for type-aware report analysis:

```
HTTP POST /api/summarize
    ↓
[Extract HTML from request]
    ↓
[Detect Report Type: Extent | Playwright | Generic]
    ↓
[Route to appropriate handler]
    ├─→ ExtentHandler (ExtentReport format)
    ├─→ PlaywrightHandler (Playwright report format)
    └─→ GenericHandler (fallback)
    ↓
[Parse HTML → Extract text with BeautifulSoup]
    ↓
[Chunk text: 12000 chars, 500 overlap]
    ↓
[Send chunks to Azure OpenAI with JSON schema]
    ↓
[Fuse responses → Return unified JSON]
    ↓
{
  "title": "...",
  "report_type": "extent|playwright|generic",
  "handler": "ExtentHandler|PlaywrightHandler|GenericHandler",
  "summary": "...",
  "test_stats": {...},
  "findings": [...],
  "risks": [...],
  "risk_score": 0-10,
  "recommendations": [...]
}
```

### File Structure
```
azure-function/
├── summarize_html/
│   ├── __init__.py           # Main HTTP handler
│   ├── handlers/
│   │   ├── handler_utils.py  # Report type detection
│   │   ├── base_handler.py   # BaseReportHandler class
│   │   ├── extent_handler.py # ExtentReport parser
│   │   └── playwright_handler.py
│   └── chunking/
│       └── text_chunking.py  # Text chunking logic
├── host.json                 # Function config
├── requirements.txt          # Dependencies
├── local.settings.json       # Secrets (DO NOT COMMIT)
├── azure-pipelines.yml       # CI/CD pipeline
└── tests/
    └── test-*.ps1           # PowerShell test scripts
```

---

## Key Conventions & Patterns

### 1. Report Type Detection
- Detect report type from HTML structure before processing
- ExtentReport: Look for `extent-report` classes, specific DOM patterns
- Playwright: Check for `report-title-container`, test runner markers
- Generic: Fallback for unknown formats

**Location**: `summarize_html/handlers/handler_utils.py`
```python
def detect_report_type(html: str) -> str:
    """Returns 'extent', 'playwright', or 'generic'"""
```

### 2. Text Chunking Strategy
- **Max chunk size**: 12,000 characters
- **Overlap**: 500 characters (preserve context across chunks)
- **Purpose**: Fit within LLM token limits while maintaining semantic coherence

**Location**: `summarize_html/chunking/text_chunking.py`

### 3. Azure OpenAI Integration
- **Deployment**: `gpt-4.1-nano` (or whatever is in local.settings.json)
- **API Version**: `2024-10-21`
- **Response Format**: JSON schema (structured output)
- **Retry Logic**: Tenacity with exponential backoff (3 attempts, max 60s)

**Location**: `local.settings.json`
```json
{
  "AZURE_OPENAI_KEY": "...",
  "AZURE_OPENAI_ENDPOINT": "...",
  "AZURE_OPENAI_DEPLOYMENT": "gpt-4.1-nano",
  "AZURE_OPENAI_API_VERSION": "2024-10-21"
}
```

### 4. Error Handling
- All errors logged with context (HTML preview, chunk count, handler type)
- Return HTTP 400 for validation errors (missing HTML)
- Return HTTP 500 for processing errors (LLM failures, timeout)
- Never expose raw Azure credentials in error messages

### 5. Testing Patterns
- Test scripts in PowerShell; inline curl for quick validation
- Sample reports bundled in scripts for offline testing
- Success check: HTTP 200 + handler type matches report type
- Validation check: risk_score is 0-10 (number)

---

## Debugging & Troubleshooting

### Function Won't Start
```powershell
# Check if port 7071 is in use
Test-NetConnection -ComputerName localhost -Port 7071

# Kill the process if needed
Get-Process | Where-Object {$_.Port -eq 7071}

# Verify requirements are installed
pip list | Select-String "azure-functions|beautifulsoup|openai|tenacity"
```

### Azure Credentials Not Found
```powershell
# Ensure local.settings.json exists and has values
Get-Content local.settings.json | ConvertFrom-Json | Format-Table

# Check environment variables are loaded
$env:AZURE_OPENAI_KEY
```

### Test Script Fails
- Check Terminal 1 (func start) for error logs
- Verify HTTP endpoint is running: `curl http://localhost:7071/api/summarize`
- Use `-SkipConnectionCheck` flag to test offline with samples

### LLM Response Invalid
- Check token limit: reduce chunk size or max chunks
- Verify JSON schema in handler is valid
- Review Azure OpenAI deployment name in local.settings.json

---

## Common Workflows

### Workflow 1: Debug a New Report Format
1. Copy HTML report to test location
2. Run: `.\test-unified.ps1 -FilePath "path\to\report.html"`
3. Check output: Is handler type correct?
4. If not, update `handler_utils.py:detect_report_type()` with new patterns
5. Re-run test to verify

### Workflow 2: Update Chunking Strategy
1. Edit `summarize_html/chunking/text_chunking.py`
2. Modify: `CHUNK_SIZE` (12000) or `OVERLAP` (500)
3. Restart function: `func start`
4. Test with large report: `.\test-unified.ps1 -FilePath "..."`
5. Monitor: Check "chunk_count" in response JSON

### Workflow 3: Improve JSON Response Quality
1. Edit handler's `SUMMARY_PROMPT` in `*.py`
2. Adjust instructions for risk scoring, finding extraction
3. Restart function
4. Test with known-problem report
5. Iterate on prompt until output quality improves

### Workflow 4: Add New Report Handler
1. Create: `summarize_html/handlers/my_handler.py`
2. Inherit from `BaseReportHandler`
3. Implement: `parse()`, `extract_test_stats()`, `extract_failures()`
4. Register in `handler_utils.py:get_handler()`
5. Add detection pattern to `detect_report_type()`
6. Create test script: `test-myreport.ps1`

---

## Deployments & CI/CD

### Azure DevOps Pipeline
- **File**: `azure-pipelines.yml`
- **Trigger**: Pushes to main branch
- **Stages**:
  1. Verify HTML artifact exists
  2. Create JSON payload with curl
  3. Invoke Azure Function
  4. Parse response + convert to Markdown
  5. Gate on risk_score threshold
  6. Publish summary as pipeline artifact

### Deploy Function to Azure
```powershell
# Prepare for deployment
func azure functionapp publish <FunctionAppName>

# Monitor: Check logs in Azure Portal
# Insights → Application Insights → Logs
```

---

## Dependencies & Key Libraries

| Package | Version | Usage |
|---------|---------|-------|
| azure-functions | ≥1.14.0 | HTTP trigger, context |
| beautifulsoup4 | ≥4.12.0 | HTML parsing |
| lxml | ≥4.9.0 | BeautifulSoup backend |
| openai | ≥1.55.0 | Azure OpenAI client |
| tenacity | ≥8.2.0 | Retry logic (exponential backoff) |
| requests | ≥2.31.0 | HTTP utilities |

---

## Tips for AI Agents

1. **Always start locally**: `func start` before testing
2. **Check logs constantly**: Terminal 1 shows all execution details
3. **Use sample data**: `test-unified.ps1 -ReportType "extent-sample"` for quick validation
4. **Preserve modular structure**: Keep handlers separate and type-focused
5. **Test incrementally**: Small changes → test → verify → commit
6. **Document changes**: Update relevant doc files if adding new features
7. **Never hardcode secrets**: Always use local.settings.json or environment variables
8. **Chunk size matters**: If token errors appear, reduce CHUNK_SIZE or overlap

---

## Related Documentation

- [Azure Function Testing Guide](./md_HowToRun_azureFn.md)
- [CI/CD Integration Guide](./md_CICD_INTEGRATION_GUIDE.md)
- [Validation & Testing Guide](./TESTING_VALIDATION_GUIDE.md)
- [Main README](../README.md)
