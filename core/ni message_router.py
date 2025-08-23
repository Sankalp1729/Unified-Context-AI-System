"""
Message Router – decides which agent handles the incoming message.
"""

from agents.parth_ingestionagent import adapter as parth
from agents.seeya_summarizer import adapter as seeya
from agents.shantanu_insightcore import adapter as shantanu
from agents.noopur_responder import adapter as noopur
from agents.atharva_visualmemory import adapter as atharva
from agents.sankalp_cognitiveagent import adapter as sankalp
from agents.yash_agentsynth import adapter as yash
from agents.nilesh_rlagent import adapter as nilesh


def route_message(raw_message):
    """
    Route raw message through the agent pipeline.
    """
    # Step 1: Parth → ingestion
    msg = parth.ingest_message(raw_message)

    # Step 2: Seeya → summarization
    summary = seeya.process(msg)

    # Step 3: Shantanu → intent
    intent = shantanu.classify_intent(summary)

    # Step 4: Noopur → reply
    reply = noopur.generate_reply(summary, intent)

    # Step 5: Atharva → media tagging (if applicable)
    tags = None
    if raw_message.get("content_type") in ["image", "video"]:
        tags = atharva.tag_media(raw_message)

    # Step 6: Sankalp → cognitive scoring
    metrics = sankalp.score(summary, reply, intent)

    # Step 7: Yash → synthetic dataset
    dataset = yash.generate_dataset(summary, intent)

    # Step 8: Nilesh → RL decision
    decision = nilesh.make_decision(metrics, dataset)

    return {
        "summary": summary,
        "intent": intent,
        "reply": reply,
        "tags": tags,
        "metrics": metrics,
        "dataset_sample": dataset[:1],
        "decision": decision
    }
