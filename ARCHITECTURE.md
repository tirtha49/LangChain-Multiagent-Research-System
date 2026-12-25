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