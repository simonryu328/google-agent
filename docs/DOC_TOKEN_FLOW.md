# 🧠 Aki Token & Message Flow (Deep Dive)

This document explains exactly how "Aki" maintains state and "thinks" multiple times across tools.

### 🏢 1. The "Stateless" Rule
The LLM API has **zero memory**. It's like a person with amnesia. If you call it 5 times, it's 5 completely separate brains. 

To solve this, our `agent.py` loop creates the **MESSAGES ARRAY**, which grows after every single action.

---

### 🔄 2. The Step-by-Step Payload Evolution

Imagine you ask: *"Find my last email and summarize it."*

#### **📍 TURN 1: The First Thought**
**SENT TO LLM:**
1. **[SYSTEM PROMPT]**: (Full instruction + XML rules) --- *Sent Every Time*
2. **[USER]**: "Find my last email and summarize it."

**RECEIVED FROM LLM:**
- **[ASSISTANT]**: `<thought> I need to list emails. </thought>` + `[Call list_emails]`

---

#### **📍 TURN 2: The Fact-Finding**
*Now Python has run the tool. To get the next thought, we must send EVERYTHING again:*

**SENT TO LLM:**
1. **[SYSTEM PROMPT]**: (Full instruction + XML rules) --- *Sent Again!*
2. **[USER]**: "Find my last email and summarize it."
3. **[ASSISTANT]**: `<thought> I need to list emails. </thought>` + `[Call list_emails]`
4. **[TOOL RESULT]**: `{"ids": ["msg_123", "msg_456"]}`

**RECEIVED FROM LLM (The "Observation"):**
- **[ASSISTANT]**: `<thought> I see the email IDs. I'll read the first one. </thought>` + `[Call get_email_details]`

---

#### **📍 TURN 3: The Final Summary**
*Now we have the email content. One final call to wrap it up:*

**SENT TO LLM:**
1. **[SYSTEM PROMPT]** --- *Sent Again!*
2. **[USER]** ...
3. **[ASSISTANT]** (Turn 1 Thought + Tool Call)
4. **[TOOL RESULT]** (Email IDs)
5. **[ASSISTANT]** (Turn 2 Thought + Tool Call)
6. **[TOOL RESULT]** (Actual email body: "Meeting at 2 PM")

**RECEIVED FROM LLM:**
- **[ASSISTANT]**: `<thought> I have the info. I'll tell the user. </thought>` "Your last email says meeting is at 2 PM."

---

### 💰 3. Why This "Fucking Tool" is Expensive
As you can see, the **Token Count** grows exponentially:
- **Turn 1**: 200 tokens
- **Turn 2**: 500 tokens
- **Turn 3**: 1,200 tokens

Total tokens for one simple request? **1,900 tokens**. 

### 🛡️ 4. Why the System Prompt is Sent Every Time
Without the `SYSTEM_PROMPT` in every call, the model in **Turn 3** would forget:
1. That it's an AI assistant named Aki.
2. That it's supposed to use `<thought>` tags.
3. How to use the calendar.

**Every single "Dynamic Thought" you see is a brand new, fresh request to the LLM containing the entire universe of context up to that point.**
