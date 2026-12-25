from src.agents.agents import search_agent, reader_agent, writer_chain, critic_chain
import re
import time
# ==========================================
#           INITIALIZE AGENTS
# ==========================================

search_agent = search_agent()
reader_agent = reader_agent()

def collect_sources(*responses):
    sources = {}
    for response in responses:
        for msg in response["messages"]:
            if msg.type == "tool":
                for title, url in re.findall(
                    r"Title: (.*)\nSource(?: URL)?: (https?://\S+)", str(msg.content)
                ):
                    sources[url] = title
    return "\n".join(
        f"[{i}] {title} - {url}" for i, (url, title) in enumerate(sources.items(), 1)
    )

# ==========================================
#         MAIN RESEARCH PIPELINE
# ==========================================

def run_research_pipeline(topic: str):

    """
    Execute the complete multi-agent research pipeline.

    Workflow:
        1. Search Agent
        2. Reader Agent
        3. Writer Chain
        4. Critic Chain

    Args:
        topic (str): Research topic provided by the user.

    Returns:
        dict: Complete research pipeline results.
    """

    if not topic or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    # ======================================
    #         PHASE 1: SEARCH AGENT
    # ======================================

    print("\n" + "=" * 60)
    print("PHASE 1: SEARCH AGENT [web_search]")
    print("=" * 60)

    search_response = search_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"""
                Research Topic: {topic}

                Find relevant, reliable and up-to-date
                information about this topic.

                Return important findings and source URLs.
                """
            }
        ]
    })

    search_result = search_response["messages"][-1].content

    search_content = ""

    if search_result:
        search_content = str(search_result).strip()

    if not search_content:
        search_content = "No relevant search content was retrieved."

    search_content = search_content[:6000]

    print("\nSearch Agent Completed!")
    print(search_content)


    # ======================================
    #         PHASE 2: READER AGENT
    # ======================================

    print("\n" + "=" * 60)
    print("PHASE 2: READER AGENT [scrape-url]")
    print("=" * 60)

    time.sleep(60)    # lets the per-minute token limit reset

    reader_response = reader_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"""
                Research Topic: {topic}

                Search Agent Findings:
                {search_content}

                Read the relevant URLs using the [scrape_url] tool.

                Extract, analyze and organize the important
                technical information from the sources.

                Preserve the original source URLs.
                """
            }
        ]
    })

    reader_result = reader_response["messages"][-1].content

    print("\nReader Agent Completed!")
    print(reader_result)

    source_list = collect_sources(search_response, reader_response)
    research = f"SOURCES:\n{source_list}\n\nFINDINGS:\n{reader_result}"

    # ======================================
    #        PHASE 3: WRITER CHAIN
    # ======================================

    print("\n" + "=" * 60)
    print("PHASE 3: WRITER CHAIN")
    print("=" * 60)

    time.sleep(60)    # lets the per-minute token limit reset

    research_report = writer_chain.invoke({
        "topic": topic,
        "research": research
    })

    research_report += f"\n\n# References\n{source_list}"

    print("\nResearch Report Generated!")
    print(research_report)


    # ======================================
    #        PHASE 4: CRITIC CHAIN
    # ======================================

    print("\n" + "=" * 60)
    print("PHASE 4: CRITIC CHAIN")
    print("=" * 60)

    time.sleep(60)    # lets the per-minute token limit reset

    critic_result = critic_chain.invoke({
        "topic": topic,
        "research": research[:5000],
        "report": research_report
    })

    print("\nCritic Evaluation Completed!")
    print(critic_result)


    # ======================================
    #        FINAL PIPELINE OUTPUT
    # ======================================

    return {
        "topic": topic,
        "search_results": search_result,
        "reader_findings": reader_result,
        "research_report": research_report,
        "critic_review": critic_result
    }