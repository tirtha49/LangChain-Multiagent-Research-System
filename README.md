# LangChain Multi-Agent Research System

A Python-based research pipeline that uses LangChain agents and Groq-hosted language models to search the web, read relevant sources, generate a technical research report, and review the report for quality.

## Architecture

## 🏗️ System Architecture

```mermaid
flowchart TD
    A(["💡 Research Topic"]) --> B["🔍 Search Agent<br/>(AgentExecutor)"]

    B <-->|Real-time web search| C["🌐 Tool 1: Tavily API"]

    B --> D[("📦 State: search_result")]

    D --> E["📖 Reader Agent<br/>(AgentExecutor)"]

    E <-->|Webpage extraction| F["🛠️ Tool 2: BeautifulSoup Scraper"]

    E --> G[("📦 State: scraped_content")]

    G --> H["✍️ Writer Chain"]
    G --> I["💬 Critic Chain"]

    H --> J(["✅ Final Output"])
    I --> J

    classDef input fill:#d1fae5,stroke:#16a34a,color:#14532d
    classDef agent fill:#e9d5ff,stroke:#9333ea,color:#581c87
    classDef tool fill:#fecaca,stroke:#dc2626,color:#7f1d1d
    classDef state fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef chain fill:#e5e7eb,stroke:#6b7280,color:#111827

    class A,J input
    class B,E agent
    class C,F tool
    class D,G state
    class H,I chain
    
## Features

- **Web search** through Tavily, limited to three relevant results per search
- **Safe webpage scraping** with URL validation and private-network rejection
- **Content extraction** using Trafilatura with Readability and BeautifulSoup fallbacks
- **Four-phase pipeline**:
  1. Search agent discovers sources
  2. Reader agent extracts and analyzes webpage content
  3. Writer chain synthesizes a structured research report
  4. Critic chain evaluates accuracy, depth, completeness, sources, and clarity
- **Source tracking** that collects titles and URLs from agent tool responses
- **Console output** for each pipeline phase and the final output dictionary

## Technology Stack

- Python 3.11
- LangChain and LangChain Core
- Groq via `langchain-groq`
- Tavily Search via `langchain-tavily`
- Requests
- Beautiful Soup
- Trafilatura
- Readability
- python-dotenv

## Project Structure

```text
LangChain-Multiagent-Research-System/
|-- main.py                         # Runnable example with a predefined topic
|-- app.py                          # Reserved entry-point file; currently empty
|-- requirements.txt                # Python dependencies
|-- src/
|   |-- agents/
|   |   `-- agents.py              # Search, reader, writer, and critic definitions
|   |-- pipelines/
|   |   `-- pipeline.py            # End-to-end research orchestration
|   `-- tools/
|       `-- tools.py               # Tavily search and safe webpage scraping tools
|-- .env                            # Local API-key configuration
|-- .gitignore
`-- LICENSE                         # Apache License 2.0
```

## Prerequisites

- Conda or another Python environment manager
- Python 3.11
- A Groq API key
- A Tavily API key

## Installation

Create and activate a Conda environment:

```bash
conda create -n agenticai python=3.11 -y
conda activate agenticai
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create or update `.env` in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Do not commit `.env` or real API keys. The file is excluded by `.gitignore`.

## Usage

The example topic is configured in `main.py`:

```python
topic = "How Cognizant is approaching the AI future?"

run_research_pipeline(topic)
```

Run the project from the project directory:

```bash
python main.py
```

To research another topic, change the `topic` value in `main.py` or call the pipeline from a Python script:

```python
from src.pipelines.pipeline import run_research_pipeline

result = run_research_pipeline("Your research topic")

print(result["research_report"])
print(result["critic_review"])
```

## Pipeline Behavior

### Search

The search agent uses `openai/gpt-oss-120b` through Groq and invokes the Tavily `web_search` tool. Search results are cleaned and limited in length before they are passed to the next stage.

### Reader

The reader agent uses the `scrape_url` tool to inspect relevant URLs. Before fetching a URL, the system validates that it uses HTTP or HTTPS and does not resolve to a private, local, reserved, or other non-global IP address. Redirects are limited to five hops, and webpage downloads are limited to 2 MB.

Content is extracted in this order:

1. Trafilatura
2. Readability
3. BeautifulSoup paragraph extraction

### Writer

The writer chain creates a report with the following sections:

- Introduction
- Fundamental Concepts
- Key Research Findings
- Technical Analysis
- Technologies and Tools
- Challenges and Limitations
- Future Scope
- Conclusion
- References

### Critic

The critic chain evaluates the final report and provides an overall score, category scores, strengths, issues, missing information, source evaluation, recommendations, and a final verdict.

## Output

`run_research_pipeline(topic)` returns a dictionary:

```python
{
    "topic": topic,
    "search_results": search_result,
    "reader_findings": reader_result,
    "research_report": research_report,
    "critic_review": critic_result,
}
```

The function also prints each phase and result to the console.

## Runtime Notes

- The pipeline includes 60-second waits between the reader, writer, and critic phases to reduce Groq per-minute rate-limit pressure.
- Each model call uses `openai/gpt-oss-120b`.
- Search and reader responses and report input are truncated at fixed limits to control prompt and tool output size.
- Source URLs are preserved in report references when available.
- The Tavily tool returns up to three search results per query.
- `app.py` is currently empty and does not run the pipeline.

## License

This project is licensed under the [Apache License 2.0](LICENSE).