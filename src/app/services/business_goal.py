import os
from src.app.services.google_model import generate_text 
from src.app.utils.utils2 import build_prompt_conversional_summary ,build_prompt_business_gola ,build_prompt_ai_recommendation ,build_prompt_gaps_evalution,build_prompt_superviser_agent
from src.app.utils.utils import save_json_text ,print_rich_text ,get_json_text
from src.app.schemas.model_schema import business_goal_schema ,conversation_details_schema ,gap_and_evalution_schema,ai_recommedation_schema,superviser_agent_schema


def set_file_name(file_path):
    return file_path






def run_superviser_agent():
    """file_name = set_file_name("gadfga")
    if file_name :
        raise RuntimeError("File not provided")"""

    conversation = get_json_text(filename=r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\dataMock_Call_01.json")
    business_goal_res = get_json_text("business_goal.json")
    gaps_and_performance = get_json_text("gap_and_performance.json")
    ai_recommedation = get_json_text("ai_recommendation.json")

    prompt =build_prompt_superviser_agent(conversation=conversation,performance=gaps_and_performance,goal_achive=business_goal_res,recommendation=ai_recommedation)

    response = generate_text(prompt,superviser_agent_schema)

    output_path =  "superviser_agent" +".json"
    save_json_text(response,output_path)

    print_rich_text(response,"Business Goal Summary BY AI","blue")



def run_ai_recommendation():
    """file_name = set_file_name("gadfga")
    if file_name :
        raise RuntimeError("File not provided")"""

    conversation = get_json_text(filename=r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\dataMock_Call_01.json")
    business_goal_res = get_json_text("business_goal.json")
    gaps_and_performance = get_json_text("gap_and_performance.json")

    prompt =build_prompt_ai_recommendation(conversation=conversation,performance=gaps_and_performance,goal_achive=business_goal_res)

    response = generate_text(prompt,ai_recommedation_schema)

    output_path =  "ai_recommendation" +".json"
    save_json_text(response,output_path)

    print_rich_text(response,"Business Goal Summary BY AI","blue")


def run_gaps_performance():
    """file_name = set_file_name("gadfga")
    if file_name :
        raise RuntimeError("File not provided")"""

    conversation = get_json_text(filename=r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\dataMock_Call_01.json")
    business_goal_res = get_json_text("business_goal.json")


    prompt =build_prompt_gaps_evalution(conversation=conversation,goal_result=business_goal_res)

    response = generate_text(prompt,gap_and_evalution_schema)

    output_path =  "gap_and_performance" +".json"
    save_json_text(response,output_path)

    print_rich_text(response,"Gap And Performance Summary BY AI","blue")



def run_business_goal():
    """file_name = set_file_name("gadfga")
    if file_name :
        raise RuntimeError("File not provided")"""

    conversation = get_json_text(filename=r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\dataMock_Call_01.json")

    prompt =build_prompt_business_gola(conversation=conversation)

    response = generate_text(prompt,business_goal_schema)

    output_path =  "business_goal" +".json"
    save_json_text(response,output_path)

    print_rich_text(response,"Business Goal Summary BY AI","blue")



def run_conversational_summary():
        
        conversation = get_json_text(filename=r"C:\Users\Admin\PycharmProjects\sales_coach\src\app\dataMock_Call_01.json")
    
        prompt =build_prompt_conversional_summary(conversation=conversation)
    
        response = generate_text(prompt,conversation_details_schema)
    
        output_path =  "conversation_details" +".json"
        save_json_text(response,output_path)
    
        print_rich_text(response,"Conversation Details Summary BY AI","blue")



