"""
Message Router – Routes raw messages through agents
"""

import uuid
from datetime import datetime

from agents.parth_ingestionagent import adapter as ingestion
from agents.seeya_summarizer import adapter as summarizer
from agents.shantanu_insightcore import adapter as insight
from agents.noopur_responder import adapter as responder
from agents.atharva_visualmemory import adapter as visual_memory
from agents.sankalp_cognitiveagent import adapter as cognitive
from agents.yash_agentsynth import adapter as synth
from agents.nilesh_rlagent import adapter as rl_agent

from core import db_connector


def route_message(raw_message: dict) -> dict:
    """
    Pass a raw message through the full agent pipeline.
    
    Args:
        raw_message (dict): The raw message from the platform API
        
    Returns:
        dict: The final processed message with all agent outputs
    """
    # Step 1 – Ingestion (Parth)
    # If the message is already normalized (has content_type and platform), use it directly
    # Otherwise, normalize it through the ingestion agent
    if 'content_type' in raw_message and 'platform' in raw_message:
        normalized = raw_message
        print("Message already normalized, skipping ingestion step")
    else:
        normalized = ingestion.process(raw_message)
        print("Message normalized through ingestion agent")
    
    # Use the message_id from the normalized message or generate a new one
    message_id = normalized.get('message_id', str(uuid.uuid4()))
    
    # Store the normalized message in the database
    db_connector.insert_message(
        message_id=message_id,
        user_id=normalized.get('user_id'),
        platform=normalized.get('platform'),
        content_type=normalized.get('content_type'),
        message_text=normalized.get('message_text'),
        media_urls=normalized.get('media_urls')
    )
    
    # Step 2 – Summarization (Seeya)
    # Generate a summary of the message
    summary_result = summarizer.process(normalized)
    summary_id = str(uuid.uuid4())
    
    # Store the summary in the database
    db_connector.insert_summary(
        summary_id=summary_id,
        message_id=message_id,
        summary=summary_result.get('output'),
        category=summary_result.get('category', 'general')
    )
    
    # Step 3 – Intent Classification (Shantanu)
    # Extract intent and memory references
    summary_data = db_connector.fetch_summary(message_id)
    intent_result = insight.process(summary_data)
    intent_id = str(uuid.uuid4())
    
    # Store the intent in the database
    db_connector.insert_intent(
        intent_id=intent_id,
        message_id=message_id,
        intent=intent_result.get('intent'),
        memory_ref=intent_result.get('memory_ref')
    )
    
    # Step 4 – Response Generation (Noopur)
    # Generate a response based on the message, summary, and intent
    message_data = db_connector.fetch_message(message_id)
    intent_data = db_connector.fetch_intent(message_id)
    
    response_result = responder.process({
        'message': message_data,
        'summary': summary_data,
        'intent': intent_data
    })
    response_id = str(uuid.uuid4())
    
    # Store the response in the database
    db_connector.insert_response(
        response_id=response_id,
        message_id=message_id,
        response_text=response_result.get('response')
    )
    
    # Step 5 – Visual Memory (Atharva)
    # Process any images or videos in the message
    visual_tags_list = []
    print(f"\nProcessing visual content for message {message_id}")
    print(f"Content type: {normalized.get('content_type')}")
    print(f"Media URLs: {normalized.get('media_urls')}")
    
    if normalized.get('content_type') in ['image', 'video']:
        # Handle both single media_url string and list of media_urls
        media_urls = normalized.get('media_urls', [])
        if isinstance(media_urls, str):
            media_urls = [media_urls]
            print(f"Converted single media URL to list: {media_urls}")
        
        print(f"Processing {len(media_urls)} media URLs")
        for media_url in media_urls:
            print(f"Processing media URL: {media_url}")
            visual_result = visual_memory.process({
                'message_id': message_id,
                'media_url': media_url
            })
            if visual_result and 'tags' in visual_result:
                tag_id = str(uuid.uuid4())
                
                # Store the visual tags in the database
                db_connector.insert_visual_tags(
                    tag_id=tag_id,
                    message_id=message_id,
                    media_url=media_url,
                    tags=visual_result.get('tags', [])
                )
                
                # Add to our local list for final output
                visual_tags_list.append({
                    "tag_id": tag_id,
                    "message_id": message_id,
                    "media_url": media_url,
                    "tags": visual_result.get('tags', []),
                    "timestamp": datetime.now().isoformat()
                })
    
    # Step 6 – Cognitive Metrics (Sankalp)
    # Calculate cognitive metrics for the message, summary, intent, and response
    response_data = db_connector.fetch_response(message_id)
    
    cognitive_result = cognitive.process({
        'message': message_data,
        'summary': summary_data,
        'intent': intent_data,
        'response': response_data
    })
    metric_id = str(uuid.uuid4())
    
    # Store the cognitive metrics in the database
    db_connector.insert_cognitive_metrics(
        metric_id=metric_id,
        message_id=message_id,
        summary_score=cognitive_result.get('summary_score', 0.0),
        intent_score=cognitive_result.get('intent_score', 0.0),
        response_score=cognitive_result.get('response_score', 0.0),
        overall_score=cognitive_result.get('overall_score', 0.0)
    )
    
    # Step 7 – Synthetic Dataset Generation (Yash)
    # Generate synthetic datasets based on the message and metrics
    metrics_data = db_connector.fetch_cognitive_metrics(message_id)
    
    synth_result = synth.process({
        'message': message_data,
        'metrics': metrics_data
    })
    dataset_id = str(uuid.uuid4())
    
    # Store the synthetic dataset in the database
    if synth_result.get('dataset_content'):
        db_connector.insert_dataset(
            dataset_id=dataset_id,
            source_message_ids=[message_id],
            dataset_type=synth_result.get('dataset_type', 'general'),
            dataset_content=synth_result.get('dataset_content')
        )
    
    # Step 8 – Reinforcement Learning (Nilesh)
    # Make RL decisions based on the message, response, and metrics
    rl_result = rl_agent.process({
        'message': message_data,
        'response': response_data,
        'metrics': metrics_data
    })
    state_id = str(uuid.uuid4())
    
    # Store the RL state in the database
    db_connector.insert_rl_state(
        state_id=state_id,
        message_id=message_id,
        state=rl_result.get('state', {}),
        action=rl_result.get('action', {}),
        reward=rl_result.get('reward', 0.0)
    )
    
    # Prepare the final output with all the processed data
    final_output = {
        'message_id': message_id,
        'message': message_data,
        'summary': summary_data,
        'intent': intent_data,
        'response': response_data,
        'visual_tags': visual_tags_list if visual_tags_list else db_connector.fetch_visual_tags(message_id),
        'metrics': metrics_data,
        'rl_decision': rl_result
    }
    
    return final_output
