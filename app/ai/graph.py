import os
import json
from langgraph.graph import StateGraph, START, END

from ai.state import AnalystState
from ai.router import route_question
from ai.tools import (
    get_top_overpriced_products,
    get_cheapest_competitor_vendors,
    get_category_summary,
    get_product_explanation,
)
from ai.prompts import SYSTEM_PROMPT


def router_node(state: AnalystState):
    route = route_question(state["question"])
    return {
        "intent": route["intent"],
        "category": route.get("category"),
        "product_keyword": route.get("product_keyword"),
    }


def tool_node(state: AnalystState):
    intent = state.get("intent")
    category = state.get("category")
    product_keyword = state.get("product_keyword")

    if intent == "top_overpriced":
        table = get_top_overpriced_products(limit=10)
        return {"result_table": table}

    if intent == "category_analysis":
        summary, table = get_category_summary(category)
        return {
            "result_table": {
                "summary": summary,
                "table": table,
            }
        }

    if intent == "competitor_analysis":
        table = get_cheapest_competitor_vendors(limit=10)
        return {"result_table": table}

    if intent == "product_explanation":
        summary, table = get_product_explanation(product_keyword)
        return {
            "result_table": {
                "summary": summary,
                "table": table,
            }
        }

    return {
        "error": "I could not map that question to a supported analysis path."
    }


def template_response(intent, result, error):
    if error:
        return (
            "I could not confidently answer that yet. Try asking about overpriced products, "
            "a specific category, the cheapest competitor, or why a product was flagged."
        )

    if intent == "top_overpriced":
        count = len(result)
        if count == 0:
            return "No overpriced products were found."
        top_row = result.iloc[0]
        return (
            f"I found {count} high-priority products for pricing review. "
            f"The top item is '{top_row['diy_title']}', with an average price index of "
            f"{top_row['avg_price_index']:.2f} and {int(top_row['high_conf_match_count'])} "
            f"high-confidence matches."
        )

    if intent == "competitor_analysis":
        if len(result) == 0:
            return "No competitor insight is available."
        top_vendor = result.iloc[0]
        return (
            f"The competitor most frequently appearing as the cheapest benchmark is "
            f"'{top_vendor['competitor_vendor']}', across {int(top_vendor['product_count'])} products."
        )

    if intent == "category_analysis":
        summary = result["summary"]
        if not summary:
            return "I could not find that category in the current dataset."
        return (
            f"In category '{summary['category']}', there are {summary['product_count']} products. "
            f"{summary['overpriced_count']} are flagged as overpriced, with an average price index of "
            f"{summary['avg_price_index']:.2f}. I also listed the top pricing outliers below."
        )

    if intent == "product_explanation":
        summary = result["summary"]
        if not summary:
            return "I could not find a matching product for that query."
        gap_pct = (summary["avg_price_index"] - 1) * 100
        direction = "above" if gap_pct >= 0 else "below"
        return (
            f"'{summary['diy_title']}' is flagged because its average price index is "
            f"{summary['avg_price_index']:.2f}, which is about {abs(gap_pct):.1f}% {direction} "
            f"the matched benchmark, based on {int(summary['high_conf_match_count'])} "
            f"high-confidence competitor matches."
        )

    return (
        "I can help with overpriced products, category summaries, cheapest competitors, "
        "or product explanations."
    )


def llm_generate_answer(question, intent, result, fallback_answer):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return fallback_answer

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        # Keep only a compact evidence payload
        if hasattr(result, "to_dict"):  # DataFrame
            evidence = result.head(5).to_dict(orient="records")
        elif isinstance(result, dict):
            evidence = {}
            if "summary" in result:
                evidence["summary"] = result["summary"]
            if "table" in result and hasattr(result["table"], "to_dict"):
                evidence["table_preview"] = result["table"].head(5).to_dict(orient="records")
        else:
            evidence = str(result)

        prompt = f"""
User question:
{question}

Detected intent:
{intent}

Structured evidence:
{json.dumps(evidence, ensure_ascii=False, indent=2)}

Draft answer:
{fallback_answer}

Write a grounded business summary for a merchandiser.
"""

        response = client.responses.create(
            model="gpt-5-mini",
            instructions=SYSTEM_PROMPT,
            input=prompt,
        )

        if getattr(response, "output_text", None):
            return response.output_text.strip()

        return fallback_answer

    except Exception:
        return fallback_answer


def response_node(state: AnalystState):
    intent = state.get("intent")
    result = state.get("result_table")
    error = state.get("error")
    question = state.get("question", "")

    fallback_answer = template_response(intent, result, error)
    final_answer = llm_generate_answer(question, intent, result, fallback_answer)

    return {"answer": final_answer}


def build_graph():
    graph = StateGraph(AnalystState)
    graph.add_node("router", router_node)
    graph.add_node("tool", tool_node)
    graph.add_node("response", response_node)

    graph.add_edge(START, "router")
    graph.add_edge("router", "tool")
    graph.add_edge("tool", "response")
    graph.add_edge("response", END)

    return graph.compile()


pricing_analyst_graph = build_graph()