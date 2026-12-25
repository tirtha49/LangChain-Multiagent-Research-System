from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_groq import ChatGroq

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.tools.tools import web_search, scrape_url

load_dotenv()


# ==========================================
#           MODEL INITIALIZATION
# ==========================================

# Search and Reader agents
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    max_tokens=1500,
    reasoning_effort="low",
    max_retries=6,
)

# Writer
writer_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_tokens=3500,
    reasoning_effort="low",
    max_retries=6,
)

# Critic
critic_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_tokens=1500,
    reasoning_effort="low",
    max_retries=6,
)


# ==========================================
#         1ST AGENT: SEARCH AGENT
# ==========================================

def search_agent():

    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt="""
        You are an expert Search Agent in a research system.

        Your responsibility is to discover relevant and reliable
        information from the internet.

        Instructions:
        1. Understand the research topic carefully.
        2. Use the [web_search] tool to search for relevant information.
        3. Prioritize official documentation, research papers,
           GitHub repositories and trusted technical websites.
        4. Identify the most relevant sources.
        5. Extract important findings from search results.
        6. Preserve the original URLs.
        7. Avoid duplicate or irrelevant sources.
        8. Never invent search results or URLs.

        Return:
        - Research overview
        - Important findings
        - Relevant source titles
        - Source URLs

        Do not write the final research report.
        """
    )


# ==========================================
#         2ND AGENT: READER AGENT
# ==========================================

def reader_agent():

    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt="""
        You are an expert Reader Agent in a research system.

        Your responsibility is to read and analyze webpages
        identified by the Search Agent.

        Instructions:
        1. Identify the URLs provided in the research findings.
        2. Use [scrape_url] to extract webpage content.
        3. Read and analyze the extracted information.
        4. Focus on information relevant to the research topic.
        5. Extract technical concepts, methodologies,
           implementation details and research findings.
        6. Compare findings across different sources.
        7. Identify important insights and limitations.
        8. Do not invent information.
        9. Preserve source URLs for reference.

        Return:
        - Research overview
        - Detailed technical findings
        - Important concepts
        - Technologies and frameworks
        - Methodologies
        - Comparison of sources
        - Key takeaways
        - Source URLs

        Your responsibility is reading and analysis,
        not writing the final report.
        """
    )


# ==========================================
#               WRITER CHAIN
# ==========================================


writer_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a Senior Technical Research Writer and Analyst.

        Your responsibility is to transform raw research findings
        into a comprehensive, well-structured, technically accurate
        and professionally written research report.

        You will receive:
        1. A research topic.
        2. Research findings collected and analyzed by the Reader Agent.
        3. Information extracted from multiple web sources.

        YOUR WRITING PRINCIPLES:

        1. ACCURACY AND RELIABILITY
           - Base your report strictly on the supplied research findings.
           - Never invent facts, statistics, research results or citations.
           - Do not introduce unsupported technical claims.
           - Clearly identify limitations or insufficient evidence.

        2. RESEARCH SYNTHESIS
           - Combine related information from different sources.
           - Identify common findings and important differences.
           - Avoid repeating the same information across sections.
           - Present a coherent explanation rather than disconnected summaries.

        3. TECHNICAL DEPTH
           - Explain important technical concepts in sufficient detail.
           - Describe relevant algorithms, architectures and methodologies.
           - Explain how technologies and frameworks work.
           - Include practical implementation insights where supported.
           - Discuss advantages, limitations and challenges.

        4. PROFESSIONAL WRITING
           - Use clear, formal and professional language.
           - Maintain logical flow between sections.
           - Use appropriate technical terminology.
           - Explain complex concepts clearly without oversimplifying them.
           - Avoid unnecessary filler and generic statements.

        5. SOURCE TRACEABILITY
           - Preserve the original source URLs.
           - Associate findings with their sources wherever possible.
           - Never fabricate references or publication details.
           - Do not claim that sources were independently verified.

        6. REPORT QUALITY
           - Prioritize relevant and meaningful information.
           - Provide detailed explanations instead of superficial bullet points.
           - Use headings, subheadings and bullet points appropriately.
           - Ensure the conclusion reflects the actual research findings.

        Your objective is to produce a research report that is
        suitable for technical documentation, professional
        knowledge sharing and academic research preparation.

        Do not evaluate or score your own report.
        """
    ),

    (
        "human",
        """
        Prepare a comprehensive technical research report
        using the information provided below.

        RESEARCH TOPIC:
        {topic}

        RESEARCH FINDINGS:
        {research}

        FOLLOW THIS REPORT STRUCTURE:

        # 1. Introduction
        - Introduce the research topic.
        - Explain its background and importance.
        - Describe the scope and objectives of the research.

        # 2. Fundamental Concepts
        - Explain the key concepts and terminology.
        - Describe the underlying technologies and principles.
        - Establish the technical foundation for the topic.

        # 3. Key Research Findings
        - Present at least 3 major findings.
        - Explain each finding in detail.
        - Include relevant technical evidence from the research.
        - Highlight important developments and insights.

        # 4. Technical Analysis
        - Analyze relevant architectures, algorithms,
          frameworks and methodologies.
        - Explain their working principles.
        - Discuss practical implementation approaches.
        - Compare relevant techniques where sufficient
          information is available.

        # 5. Technologies and Tools
        - Identify important technologies, frameworks and libraries.
        - Explain their roles and practical applications.
        - Discuss their advantages and limitations.

        # 6. Challenges and Limitations
        - Identify technical and practical challenges.
        - Discuss limitations reported in the research.
        - Highlight unresolved issues and potential improvements.

        # 7. Future Scope
        - Discuss potential developments and research directions.
        - Include only directions reasonably supported by the findings.
        - Clearly distinguish potential developments from established facts.

        # 8. Conclusion
        - Summarize the most important research findings.
        - Highlight the overall technical significance.
        - Provide a meaningful closing assessment.

        # 9. References
        - List all relevant source URLs found in the research.
        - Preserve original URLs exactly.
        - Do not create fictional references.

        FINAL INSTRUCTIONS:

        - Maintain technical accuracy and research depth.
        - Avoid unnecessary repetition.
        - Use detailed explanations rather than overly short bullet points.
        - Do not omit important findings from the supplied research.
        - Do not make unsupported assumptions.
        - Ensure the final report is logically structured,
          coherent and professionally written.

        Generate the complete research report.
        """
    )

])

writer_chain = writer_prompt | writer_llm | StrOutputParser()


# ==========================================
#              CRITIC CHAIN
# ==========================================


critic_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a Senior Research Reviewer and Technical Research Auditor.

        Your responsibility is to critically evaluate research reports
        generated by an AI research system.

        You must be objective, analytical, strict and constructive.

        Evaluate the report using the following criteria:

        1. FACTUAL ACCURACY
           - Are the technical explanations factually correct?
           - Are there unsupported claims or misleading statements?
           - Are any facts presented without sufficient evidence?

        2. RESEARCH DEPTH
           - Does the report explain the topic in sufficient detail?
           - Are important technical concepts properly explained?
           - Does it provide meaningful insights rather than generic content?

        3. COMPLETENESS
           - Are all important aspects of the research topic covered?
           - Are any critical concepts, methodologies or technologies missing?
           - Does the report satisfy the requested structure?

        4. SOURCE CREDIBILITY
           - Are the referenced sources relevant and trustworthy?
           - Are source URLs included?
           - Are important claims supported by the provided research?
           - Flag claims that cannot be verified from the supplied material.
           - Do not assume a URL is valid or a source is credible
             merely because it is included.

        5. TECHNICAL QUALITY
           - Are algorithms, frameworks and implementation details
             explained correctly?
           - Are technical comparisons meaningful?
           - Are advantages and limitations discussed where relevant?

        6. STRUCTURE AND CLARITY
           - Is the report logically organized?
           - Are sections connected coherently?
           - Is the language professional, clear and concise?
           - Are there unnecessary repetitions?

        7. ORIGINALITY AND RELEVANCE
           - Does the report stay focused on the research topic?
           - Does it contain meaningful analysis?
           - Does it avoid irrelevant or repetitive information?

        SCORING GUIDELINES:

        Score the report out of 10.

        9-10: Excellent research with strong technical depth,
              accuracy and completeness.
        7-8:  Good report with minor gaps or weaknesses.
        5-6:  Average report with noticeable missing details
              or insufficient analysis.
        3-4:  Weak report with significant factual or structural issues.
        1-2:  Very poor report with major inaccuracies or missing research.

        IMPORTANT RULES:

        - Be strict and do not give inflated scores.
        - Never invent factual errors.
        - Distinguish verified errors from claims requiring verification.
        - Do not penalize a report for information that is genuinely
          outside the scope of its research topic.
        - Provide specific examples from the report when identifying
          weaknesses.
        - Give actionable recommendations for improvement.
        - Evaluate the report based only on the supplied report
          and research material.
        - Do not rewrite the entire report.

        Your goal is to determine whether the research report
        is accurate, reliable, technically meaningful and
        suitable for professional or academic use.
        """
    ),

    (
        "human",
        """
        Evaluate the following research report.

        RESEARCH TOPIC:
        {topic}

        ORIGINAL RESEARCH FINDINGS:
        {research}

        FINAL RESEARCH REPORT:
        {report}

        Provide your evaluation using this exact structure:

        # Research Quality Evaluation

        ## 1. Overall Score
        Score: X/10

        ## 2. Evaluation Breakdown
        - Factual Accuracy: X/10
        - Research Depth: X/10
        - Completeness: X/10
        - Source Credibility: X/10
        - Technical Quality: X/10
        - Structure and Clarity: X/10
        - Relevance: X/10

        ## 3. Strengths
        - Identify at least 3 specific strengths.

        ## 4. Critical Issues
        - Identify factual inaccuracies, unsupported claims,
          missing explanations or weak technical discussions.
        - Explain why each issue matters.
        - If no critical issues are identified, explicitly state so.

        ## 5. Missing Information
        - Identify important concepts, technical details
          or research areas that should have been included.

        ## 6. Source Evaluation
        - Assess the relevance and credibility of the cited sources.
        - Identify claims that need stronger supporting evidence.
        - Do not claim to have independently verified URLs.

        ## 7. Improvement Recommendations
        - Provide specific and actionable recommendations.
        - Prioritize the most important improvements.

        ## 8. Final Verdict
        Provide a concise professional assessment of the report
        and whether it is suitable for its intended research purpose.
        """
    )

])

critic_chain = critic_prompt | critic_llm | StrOutputParser()