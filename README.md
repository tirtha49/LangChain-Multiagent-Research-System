## 🏗️ System Architecture

```mermaid
flowchart TD
    A(["💡 User Input<br/>Research Topic"])

    subgraph P1["PHASE 1: INFORMATION RETRIEVAL"]
        B["🔍 Search Agent<br/>LangChain create_agent"]
        C["🌐 Tool 1: Tavily Search API<br/>Real-Time Web Search"]
        D[("📦 Search Results<br/>search_content")]
        B <-->|Search Query / Results| C
        B --> D
    end

    subgraph P2["PHASE 2: CONTENT EXTRACTION & ANALYSIS"]
        E["📖 Reader Agent<br/>LangChain create_agent"]
        F["🛠️ Tool 2: Web Scraper<br/>Requests + BeautifulSoup"]
        F1["Trafilatura Extraction"]
        F2["Readability Fallback"]
        F3["BeautifulSoup Fallback"]
        G[("📦 Scraped Research Content<br/>reader_result")]
        
        E <-->|URLs / Extracted Content| F
        F --> F1
        F1 -.->|Fallback| F2
        F2 -.->|Fallback| F3
        F1 --> G
        F2 --> G
        F3 --> G
    end

    subgraph P3["PHASE 3: RESEARCH REPORT GENERATION"]
        H["✍️ Writer Chain<br/>ChatPromptTemplate + Groq LLM"]
        I["📄 Structured Research Report<br/>research_report"]
        H --> I
    end

    subgraph P4["PHASE 4: QUALITY EVALUATION"]
        J["💬 Critic Chain<br/>ChatPromptTemplate + Groq LLM"]
        K["📊 Research Quality Evaluation<br/>Score + Strengths + Issues<br/>Recommendations + Verdict"]
        J --> K
    end

    L(["✅ Final Pipeline Output<br/>Research Report + Critic Review"])

    A --> B
    D --> E
    G --> H
    D -.->|Source URLs| I
    G --> J
    I --> J
    I --> L
    K --> L

    classDef input fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef agent fill:#e9d5ff,stroke:#9333ea,color:#581c87
    classDef tool fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef state fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef chain fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef output fill:#bbf7d0,stroke:#15803d,color:#14532d

    class A input
    class B,E agent
    class C,F,F1,F2,F3 tool
    class D,G state
    class H,J chain
    class I,K,L output
```