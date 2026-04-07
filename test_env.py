import json
from env import OfficeAssistantEnv
from schema import OfficeAction

def print_obs(obs):
    print("Current Tasks Status (Scores 0.0 to 1.0):", obs['tasks_status'])

def main():
    env = OfficeAssistantEnv()
    obs = env.reset()
    
    actions = [
        OfficeAction(tool="categorize_email", params={"email_id": "1", "category": "Work"}),
        OfficeAction(tool="categorize_email", params={"email_id": "2", "category": "Personal"}),
        OfficeAction(tool="categorize_email", params={"email_id": "3", "category": "Spam"}),
        OfficeAction(tool="book_calendar", params={"title": "CEO Sync - Priority Override", "start": "10:00", "end": "10:30"}),
        OfficeAction(tool="clean_data", params={"contact_id": "1", "clean_name": "John Doe", "clean_email": "john.d@company.com"}),
        OfficeAction(tool="clean_data", params={"contact_id": "2", "clean_name": "Mary Smith", "clean_email": "mary@smith.com"}),
        OfficeAction(tool="clean_data", params={"contact_id": "3", "clean_name": "Alex Jones", "clean_email": "alex.jones@co.uk"}),
    ]
    with open("simulation_log.md", "w", encoding="utf-8") as f:
        f.write("====================================\n")
        f.write("INITIAL ENVIRONMENT STATE BOUNDARIES\n")
        f.write("====================================\n")
        f.write("```json\n" + json.dumps(obs, indent=2) + "\n```\n")
        f.write("\n------------------------------------\n\n")
        
        for step, action in enumerate(actions, 1):
            f.write(f"### Step {step}\n")
            f.write(f"- **Agent Tool Choice**: `{action.tool}`\n")
            f.write(f"- **Agent Parameters**: `{action.params}`\n\n")
            
            obs, reward, done, info = env.step(action)
            
            f.write(f"**Received Reward**: `{reward:.2f}`\n")
            f.write(f"**Last Action Evaluated As Success**: `{info.get('last_action_success')}`\n")
            f.write(f"**Current Tasks Status**: `{obs['tasks_status']}`\n\n")
            
            if done:
                f.write("====================================\n")
                f.write("ENVIRONMENT REACHED DONE STATE (SUCCESS)\n")
                f.write(f"**Total Steps Taken**: {obs['current_step']}\n")
                f.write("====================================\n")
                break

if __name__ == "__main__":
    main()
