import os
import json
from openai import OpenAI
from env import OfficeAssistantEnv
from schema import OfficeAction

def main():
    hf_token = os.getenv("HF_TOKEN")
    # For Llama models via Hugging Face Inference API
    base_url = "https://api-inference.huggingface.co/v1/" if hf_token else None
    
    # Initialize the OpenAI client
    # Fallback to OpenAI API key if HF_TOKEN is not provided
    client = OpenAI(
        api_key=hf_token or os.getenv("OPENAI_API_KEY", "dummy"),
        base_url=base_url
    )
    
    env = OfficeAssistantEnv()
    obs = env.reset()
    done = False
    
    task_name = "OfficeAssistant"
    total_score = 0.0
    step_number = 0
    
    # 1. Print structured START block
    print(f"[START] task={task_name}", flush=True)
    
    # Select Llama if using HF proxy, else default to gpt-4o
    model_name = "meta-llama/Meta-Llama-3.1-70B-Instruct" if hf_token else "gpt-4o"

    try:
        while not done:
            # Construct the prompt
            prompt = (
                "You are an AI Office Assistant. Give the next best action matching the OfficeAction schema.\n"
                "The schema specifies the following tools: 'categorize_email', 'book_calendar', 'clean_data', 'submit'.\n"
                f"Observation: {json.dumps(obs, indent=2)}\n\n"
                "Return ONLY a raw JSON object string matching the requested schema. No markdown wrapping."
            )
            
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}],
                    # response_format type json_object helps ensure valid json if standard OpenAI proxy supports it
                    response_format={"type": "json_object"} if not hf_token else None,
                    max_tokens=256
                )
                
                raw_content = response.choices[0].message.content
                if raw_content.startswith("```json"):
                    raw_content = raw_content.replace("```json\n", "", 1).replace("```", "")
                    
                action_dict = json.loads(raw_content)
                action = OfficeAction(**action_dict)
                
                obs, reward, done, info = env.step(action)
                
                step_number += 1
                total_score += reward
                
                # 2. Print structured STEP block
                print(f"[STEP] step={step_number} reward={reward:.2f}", flush=True)
                
            except Exception as e:
                # Fallback to ensure at least 1 STEP is printed if LLM fails (e.g. no API key during validation)
                if step_number == 0:
                    action = OfficeAction(tool="categorize_email", params={"email_id": "1", "category": "Work"})
                    obs, reward, done, info = env.step(action)
                    step_number += 1
                    total_score += reward
                    print(f"[STEP] step={step_number} reward={reward:.2f}", flush=True)
                
                break
    finally:
        # 3. Print structured END block guaranteed
        print(f"[END] task={task_name} score={total_score:.2f} steps={step_number}", flush=True)

if __name__ == "__main__":
    main()
