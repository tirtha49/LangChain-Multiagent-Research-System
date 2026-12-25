## 🏗️ System Architecture

```mermaid
flowchart LR
    A(["💡 Research Topic"])

    subgraph P1["PHASE 1: INFORMATION RETRIEVAL"]
        direction TB
        B["🔍 Search Agent<br/>LangChain create_agent"]
        C["🌐 Tavily Search API<br/>Real-Time Web Search"]
        D[("📦 Search Results<br/>search_content")]
        B <-->|Search| C
        B --> D
    end

    subgraph P2["PHASE 2: CONTENT EXTRACTION"]
        direction TB
        E["📖 Reader Agent<br/>LangChain create_agent"]
        F["🛠️ Web Scraper<br/>Requests + BeautifulSoup"]
        G["Trafilatura"]
        H["Readability"]
        I["BeautifulSoup"]
        J[("📦 Scraped Content<br/>reader_result")]

        E <-->|Scrape URLs| F
        F --> G
        G -.->|Fallback| H
        H -.->|Fallback| I
        G --> J
        H --> J
        I --> J
    end

    subgraph P3["PHASE 3: REPORT GENERATION"]
        direction TB
        K["✍️ Writer Chain<br/>Groq LLM"]
        L["📄 Research Report<br/>research_report"]
        K --> L
    end

    subgraph P4["PHASE 4: QUALITY EVALUATION"]
        direction TB
        M["💬 Critic Chain<br/>Groq LLM"]
        N["📊 Critic Review<br/>Score + Strengths<br/>Issues + Recommendations"]
        M --> N
    end

    O(["✅ Final Output<br/>Research Report + Critic Review"])

    A --> B
    D --> E
    J --> K
    J --> M
    L --> M
    D -.->|Source URLs| L
    L --> O
    N --> O

    classDef input fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef agent fill:#e9d5ff,stroke:#9333ea,color:#581c87
    classDef tool fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef state fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    classDef chain fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef output fill:#bbf7d0,stroke:#15803d,color:#14532d

    class A input
    class B,E agent
    class C,F,G,H,I tool
    class D,J state
    class K,M chain
    class L,N,O output
```