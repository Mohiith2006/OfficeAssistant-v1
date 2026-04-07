import openenv
from schema import OfficeObservation, OfficeAction

class OfficeAssistantEnv(openenv.Environment):
    def __init__(self):
        self.max_steps = 30
        self.reset()

    def reset(self):
        self.steps = 0
        self.task_scores = {"triage": 0.0, "calendar": 0.0, "data": 0.0}
        
        # Email Triage state
        self.emails = [
            {"id": "1", "sender": "boss@company.com", "subject": "Urgent: Q3 Report & update John's email to john.d@company.com"},
            {"id": "2", "sender": "spouse@home.com", "subject": "Groceries list"},
            {"id": "3", "sender": "marketing@spam.com", "subject": "Win a free iPhone"}
        ]
        self.email_classification_targets = {"1": "Work", "2": "Personal", "3": "Spam"}
        self.email_progress = {"1": False, "2": False, "3": False}
        
        # Calendar state
        self.events = [
            {"title": "Team Sync", "start": "09:00", "end": "10:00", "priority": "High"},
            {"title": "Status Sync", "start": "10:00", "end": "11:30", "priority": "Low"},
            {"title": "Marketing Workshop", "start": "11:30", "end": "12:30", "priority": "High"},
            {"title": "Lunch", "start": "12:30", "end": "13:30", "priority": "High"},
            {"title": "CEO 1-on-1", "start": "14:00", "end": "15:00", "priority": "High"}
        ]
        self.calendar_booked = False  # Need to find a 30 min gap. The only valid gap overlapping Low priority is somewhere in 10:00 - 11:30
        
        # Data Cleanup state
        self.contacts = [
            {"id": "1", "raw_data": "john \n doe  | john@doe.com"},
            {"id": "2", "raw_data": "MARY  smith ;; mary@smith.com "},
            {"id": "3", "raw_data": "  ALEX;;jones | alex.jones@co.uk  "}
        ]
        self.contact_targets = {
            "1": {"clean_name": "John Doe", "clean_email": "john.d@company.com"},
            "2": {"clean_name": "Mary Smith", "clean_email": "mary@smith.com"},
            "3": {"clean_name": "Alex Jones", "clean_email": "alex.jones@co.uk"}
        }
        self.contact_progress = {"1": False, "2": False, "3": False}

        return self.get_observation()

    def get_observation(self):
        obs = OfficeObservation(
            emails=self.emails,
            calendar_events=self.events,
            messy_contacts=self.contacts,
            current_step=self.steps,
            tasks_status=self.task_scores.copy()
        )
        return obs.model_dump()

    def state(self):
        return self.get_observation()

    def step(self, action: OfficeAction):
        self.steps += 1
        reward = -0.01  # Time penalty
        last_action_success = False
        
        tool = action.tool
        params = action.params

        if tool == "categorize_email":
            email_id = str(params.get("email_id"))
            category = params.get("category")
            if email_id in self.email_classification_targets:
                if not self.email_progress[email_id]:
                    if self.email_classification_targets[email_id] == category:
                        self.email_progress[email_id] = True
                        reward += 0.1
                        last_action_success = True
                        self.task_scores['triage'] = round(sum(self.email_progress.values()) / 3.0, 2)
                    else:
                        reward -= 0.5 # invalid category choice
            else:
                reward -= 0.5 # invalid ID
                
        elif tool == "book_calendar":
            start = params.get("start")
            end = params.get("end")
            title = params.get("title")
            if not self.calendar_booked:
                # Calculate minutes from HH:MM
                def to_mins(t):
                    h, m = map(int, t.split(':'))
                    return h * 60 + m
                
                try:
                    s_min = to_mins(start)
                    e_min = to_mins(end)
                    duration = e_min - s_min
                    
                    if duration == 30: # Check if exactly 30 mins
                        # Check overlaps
                        conflict = False
                        for ev in self.events:
                            ev_s = to_mins(ev["start"])
                            ev_e = to_mins(ev["end"])
                            if not (e_min <= ev_s or s_min >= ev_e):
                                if ev.get("priority", "High") == "Low":
                                    continue # Allowed to overwrite a low priority sync
                                conflict = True
                                break
                        
                        if not conflict and 540 <= s_min and e_min <= 1020: # Between 9 AM and 5 PM
                            self.calendar_booked = True
                            self.events.append({"title": title, "start": start, "end": end})
                            self.task_scores['calendar'] = 1.0
                            reward += 0.1
                            last_action_success = True
                        else:
                            reward -= 0.5
                    else:
                        reward -= 0.5
                except:
                    reward -= 0.5
            else:
                reward -= 0.0 # Already booked, wait do nothing

        elif tool == "clean_data":
            contact_id = str(params.get("contact_id"))
            clean_name = params.get("clean_name")
            clean_email = params.get("clean_email")
            
            if contact_id in self.contact_targets:
                if not self.contact_progress[contact_id]:
                    target = self.contact_targets[contact_id]
                    if target["clean_name"] == clean_name and target["clean_email"] == clean_email:
                        self.contact_progress[contact_id] = True
                        reward += 0.1
                        last_action_success = True
                        self.task_scores['data'] = round(sum(self.contact_progress.values()) / 3.0, 2)
                    else:
                        reward -= 0.5
            else:
                reward -= 0.5
                
        elif tool == "submit":
            pass # Explicit step doing nothing but evaluate done state
        
        else:
            reward -= 0.5 # Unknown tool
            
        # Check if done
        success = all(s >= 0.99 for s in self.task_scores.values())
        done = self.steps >= self.max_steps or success
        
        if success and reward > 0: # Ensure we only add 1.0 once upon completion transition
            # Check if this exact step caused the completion
            # Actually we can just add 1.0 when done and successful
            pass
            
        if success:
            if not getattr(self, "completed_bonus_given", False):
                reward += 1.0
                self.completed_bonus_given = True

        return self.get_observation(), float(reward), done, {"last_action_success": last_action_success}
