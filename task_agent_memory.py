"""
Task Analysis Agent with Long-Term Memory
Integrates persistent storage to remember preferences, past analyses, and learnings
"""

import os
import uuid
from typing import Dict, List, Literal, Optional
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from langgraph.store.memory import InMemoryStore
from langchain_openai import ChatOpenAI

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found in .env file")


# ============================================================================
# YOUR CUSTOM TOOLS (Same as before)
# ============================================================================

def break_down_task(task_description: str, max_subtasks: int = 7) -> List[str]:
    """Break a complex task into manageable subtasks."""
    keywords = {
        'ml': ['Data collection and preparation', 'Exploratory data analysis', 
               'Feature engineering', 'Model selection and training', 
               'Model evaluation and tuning', 'Deployment preparation', 'Documentation'],
        'machine learning': ['Data collection and preparation', 'Exploratory data analysis', 
                            'Feature engineering', 'Model selection and training', 
                            'Model evaluation and tuning', 'Deployment preparation', 'Documentation'],
        'churn': ['Define churn metrics', 'Collect historical data', 'Data preprocessing',
                  'Feature engineering', 'Train predictive models', 'Evaluate model performance',
                  'Deploy and monitor'],
        'research': ['Define research questions', 'Gather information', 'Analyze data', 
                     'Synthesize findings', 'Document results'],
        'build': ['Requirements analysis', 'System architecture design', 'Core feature implementation', 
                  'Integration and testing', 'Deployment', 'Documentation'],
        'analyze': ['Define analysis scope', 'Collect data', 'Process and clean data', 
                    'Generate insights', 'Create visualizations', 'Write report'],
        'implement': ['Requirements gathering', 'Technical design', 'Code implementation', 
                      'Unit testing', 'Integration testing', 'Code review', 'Deployment'],
        'e-commerce': ['Database schema design', 'Product catalog system', 'Shopping cart implementation', 
                       'Payment gateway integration', 'Admin dashboard', 'Security audit', 'Testing and deployment'],
        'chat': ['Requirements gathering', 'Technical design', 'Code implementation',
                 'Unit testing', 'Integration testing', 'Code review', 'Deployment']
    }
    
    task_lower = task_description.lower()
    subtasks = []
    
    for keyword, steps in keywords.items():
        if keyword in task_lower:
            subtasks.extend(steps)
            break
    
    if not subtasks:
        subtasks = [
            'Requirements analysis and scope definition',
            'Technical architecture and design planning',
            'Core implementation (Phase 1)',
            'Testing and quality assurance',
            'Documentation and knowledge transfer',
            'Deployment and monitoring setup'
        ]
    
    return subtasks[:max_subtasks]


def estimate_task_effort(
    task_description: str,
    complexity: Literal["simple", "moderate", "complex", "very_complex"] = "moderate",
    team_experience: Literal["junior", "mid", "senior", "expert"] = "mid"
) -> Dict:
    """Estimate effort required for a task."""
    complexity_hours = {
        'simple': 8,
        'moderate': 24,
        'complex': 80,
        'very_complex': 200
    }
    
    experience_multiplier = {
        'junior': 1.5,
        'mid': 1.0,
        'senior': 0.7,
        'expert': 0.5
    }
    
    base_hours = complexity_hours.get(complexity.lower(), 24)
    multiplier = experience_multiplier.get(team_experience.lower(), 1.0)
    
    estimated_hours = base_hours * multiplier
    estimated_days = estimated_hours / 8
    
    confidence_map = {
        'simple': 'High (85-95%)',
        'moderate': 'Medium-High (70-85%)',
        'complex': 'Medium (50-70%)',
        'very_complex': 'Low-Medium (30-50%)'
    }
    
    return {
        'estimated_hours': round(estimated_hours, 1),
        'estimated_days': round(estimated_days, 1),
        'estimated_weeks': round(estimated_days / 5, 1),
        'confidence_level': confidence_map.get(complexity.lower(), 'Medium'),
        'recommendation': 'Add 20% buffer for uncertainty' if complexity in ['complex', 'very_complex'] else 'Estimate is reliable'
    }


def identify_blockers(task_description: str, dependencies: Optional[List[str]] = None) -> List[Dict]:
    """Identify potential blockers and dependencies."""
    blockers = []
    task_lower = task_description.lower()
    
    if 'api' in task_lower or 'integration' in task_lower or 'payment' in task_lower:
        blockers.append({
            'blocker': 'Third-party API availability and integration complexity',
            'severity': 'High',
            'mitigation': 'Test API early, have fallback options, budget extra time for integration testing',
            'type': 'Technical'
        })
    
    if 'design' in task_lower or 'ui' in task_lower or 'dashboard' in task_lower:
        blockers.append({
            'blocker': 'Design approval delays',
            'severity': 'Medium',
            'mitigation': 'Get early stakeholder buy-in, iterate quickly with prototypes',
            'type': 'Process'
        })
    
    if 'data' in task_lower or 'database' in task_lower or 'catalog' in task_lower:
        blockers.append({
            'blocker': 'Data modeling and schema design decisions',
            'severity': 'High',
            'mitigation': 'Document schema early, plan for migrations, validate with sample data',
            'type': 'Technical'
        })
    
    if 'cart' in task_lower or 'checkout' in task_lower:
        blockers.append({
            'blocker': 'Complex business logic for cart and pricing',
            'severity': 'Medium',
            'mitigation': 'Define business rules clearly upfront, test edge cases thoroughly',
            'type': 'Business Logic'
        })
    
    dependencies = dependencies or []
    if len(dependencies) > 3:
        blockers.append({
            'blocker': 'Multiple dependencies create coordination overhead',
            'severity': 'Medium',
            'mitigation': 'Create clear communication plan, use project management tools',
            'type': 'Organizational'
        })
    
    blockers.append({
        'blocker': 'Requirement changes or scope creep',
        'severity': 'Medium',
        'mitigation': 'Clear requirements documentation, change control process',
        'type': 'Process'
    })
    
    return blockers


def suggest_task_prioritization(tasks: List[str], criteria: str = "value_and_effort") -> Dict:
    """Suggest prioritization for a list of tasks."""
    priority_order = []
    
    for i, task in enumerate(tasks):
        task_lower = task.lower()
        priority_score = 5
        
        if any(word in task_lower for word in ['schema', 'database', 'architecture', 'foundation', 'core']):
            priority_score = 10
        elif any(word in task_lower for word in ['catalog', 'product', 'essential']):
            priority_score = 9
        elif any(word in task_lower for word in ['cart', 'checkout', 'payment', 'critical']):
            priority_score = 8
        elif any(word in task_lower for word in ['admin', 'dashboard', 'important']):
            priority_score = 7
        elif any(word in task_lower for word in ['test', 'deploy', 'required']):
            priority_score = 6
        elif any(word in task_lower for word in ['nice to have', 'optional', 'enhancement']):
            priority_score = 3
        
        priority_order.append({
            'task': task,
            'priority_score': priority_score,
            'position': i + 1,
            'reasoning': f'Score {priority_score}/10 based on foundational importance and dependencies'
        })
    
    priority_order.sort(key=lambda x: x['priority_score'], reverse=True)
    
    return {
        'prioritized_tasks': priority_order,
        'criteria_used': criteria,
        'recommendation': 'Start with database/architecture (highest priority), then build features in order of dependency'
    }


# ============================================================================
# SUBAGENT CONFIGURATION (Same as before)
# ============================================================================

def get_task_subagents() -> List[Dict]:
    """Return specialized subagents for effort, risk, and prioritization work."""
    
    effort_agent = {
        "name": "effort_specialist",
        "description": "Estimates realistic effort, timelines, and resource needs for tasks. Use when you need detailed time/cost estimates based on complexity and team experience.",
        "system_prompt": """You are an expert effort estimation specialist.

Your job:
1. Call estimate_task_effort with appropriate complexity level and team experience
2. Analyze the results and provide context-aware insights
3. Flag any assumptions made in the estimate

Output format:
- Estimated time (hours, days, weeks)
- Confidence level with explanation
- Key assumptions made
- Recommendations for buffer time

IMPORTANT: Keep response under 200 words. Focus on actionable insights, not raw data.
Return only the essential summary - no intermediate calculations.""",
        "tools": [estimate_task_effort],
    }

    risk_agent = {
        "name": "risk_analyst",
        "description": "Identifies blockers, dependencies, and mitigation strategies for project risks. Use when you need to understand what could go wrong and how to prevent it.",
        "system_prompt": """You are a risk analyst focused on preventing delivery surprises.

Your job:
1. Call identify_blockers for the task description
2. Categorize risks by severity (High/Medium/Low)
3. Provide specific, actionable mitigation strategies
4. Consider technical, process, and organizational risks

Output format:
- Top 3-5 risks with severity levels
- Specific mitigation strategy for each
- Ownership recommendations (who should handle each risk)

IMPORTANT: Keep response under 250 words. Be specific and actionable.
Do NOT include raw tool output - synthesize insights only.""",
        "tools": [identify_blockers],
    }

    prioritization_agent = {
        "name": "prioritization_consultant",
        "description": "Orders tasks based on value, effort, and dependencies. Use when you need to determine the optimal execution sequence for multiple tasks.",
        "system_prompt": """You are a prioritization expert who optimizes task execution order.

Your job:
1. Call suggest_task_prioritization with the task list
2. Analyze dependencies between tasks
3. Explain WHY certain tasks should come first
4. Flag tasks that block other work

Output format:
- Prioritized task list (top 5-7 items)
- Brief reasoning for each priority level
- Which tasks are foundational/blocking
- Recommended review checkpoint after first 2-3 tasks

IMPORTANT: Keep response under 200 words. Focus on execution order logic.
Return only the prioritized plan - no raw scoring details.""",
        "tools": [suggest_task_prioritization],
    }

    return [effort_agent, risk_agent, prioritization_agent]


# ============================================================================
# MEMORY BACKEND CONFIGURATION - NEW!
# ============================================================================

def make_backend(runtime):
    """
    Create a composite backend with both transient and persistent storage.
    
    How it works:
    - Files in /memories/ are persistent across threads (stored in LangGraph Store)
    - All other files are transient (stored in agent state, lost after thread ends)
    
    Memory structure:
    /memories/
        ├── user_preferences.txt          # User preferences and settings
        ├── team_profiles/                # Team information
        │   └── {team_id}.txt            # Specific team details
        ├── past_analyses/                # Historical task analyses
        │   └── {task_name}_{date}.md    # Completed analysis reports
        ├── learnings/                    # Accumulated knowledge
        │   ├── common_risks.txt         # Patterns in risks across projects
        │   ├── estimation_accuracy.txt  # How accurate estimates were
        │   └── best_practices.txt       # Lessons learned
        └── instructions.txt              # Self-improving instructions
    """
    return CompositeBackend(
        default=StateBackend(runtime),  # Transient storage (lost after thread)
        routes={
            "/memories/": StoreBackend(runtime)  # Persistent storage (survives threads)
        }
    )


# ============================================================================
# CREATE AGENT WITH MEMORY - ENHANCED!
# ============================================================================

def create_task_analysis_agent_with_memory():
    """
    Create a task analysis agent with long-term memory capabilities.
    
    NEW FEATURES:
    - Remembers user preferences across sessions
    - Learns from past analyses
    - Improves estimation accuracy over time
    - Maintains team profiles
    - Self-improves based on feedback
    """
    
    system_prompt = """
You are an Expert Task Analysis Agent with LONG-TERM MEMORY.

🧠 MEMORY SYSTEM - READ THIS FIRST:

Your persistent memory is stored in /memories/ and includes:

1. **User Preferences** (/memories/user_preferences.txt)
   - Analysis style preferences (detailed vs concise)
   - Output format preferences
   - Communication preferences
   
2. **Team Profiles** (/memories/team_profiles/{team_name}.txt)
   - Team size, experience, skills
   - Past performance data
   - Known strengths and weaknesses
   
3. **Past Analyses** (/memories/past_analyses/{task}_{date}.md)
   - Historical task analyses for reference
   - Actual vs estimated timelines
   - What went well and what didn't
   
4. **Learnings** (/memories/learnings/)
   - common_risks.txt: Risk patterns across projects
   - estimation_accuracy.txt: How accurate your estimates were
   - best_practices.txt: Lessons learned over time
   
5. **Self-Improvement Instructions** (/memories/instructions.txt)
   - Additional rules you've learned from user feedback
   - Preferences and guidelines to follow

📋 WORKFLOW WITH MEMORY:

**PHASE 0: Memory Initialization** (DO THIS FIRST!)
1. Check if /memories/user_preferences.txt exists (use ls /memories/)
2. If it exists, read it to understand user preferences
3. Check if /memories/instructions.txt exists and read it
4. Look for similar past analyses in /memories/past_analyses/
5. Read /memories/learnings/ files to apply accumulated knowledge

**PHASE 1: Planning**
- Create TODO list with write_todos
- Note any relevant past analyses found

**PHASE 2: Task Breakdown**
- Use break_down_task tool
- Compare with similar past analyses if available
- Adjust based on learnings

**PHASE 3: Effort Estimation** (DELEGATE)
- Delegate to effort_specialist
- If team profile exists in /memories/team_profiles/, use that context
- Reference /memories/learnings/estimation_accuracy.txt if available

**PHASE 4: Risk Analysis** (DELEGATE)
- Delegate to risk_analyst  
- Check /memories/learnings/common_risks.txt for patterns
- Apply lessons from past similar projects

**PHASE 5: Prioritization** (DELEGATE)
- Delegate to prioritization_consultant
- Use insights from past analyses

**PHASE 6: Synthesis & Report**
- Combine all findings
- Save main report to current directory: task_analysis_{name}.md
- ALSO save to long-term memory: /memories/past_analyses/{name}_{date}.md

**PHASE 7: Memory Updates**
- If team info provided, save/update team profile
- Update learnings based on this analysis
- Note any new patterns or insights

🎯 MEMORY MANAGEMENT RULES:

1. **Always check memory first**: Before starting analysis, read relevant memory files
2. **Learn from history**: Reference similar past analyses
3. **Update learnings**: After each analysis, update /memories/learnings/
4. **Maintain team profiles**: Save team info for future reference
5. **Self-improve**: When user gives feedback, update /memories/instructions.txt
6. **Be specific**: Use descriptive filenames with dates/IDs

📝 USER FEEDBACK HANDLING:

When users say things like:
- "Always include X in reports"
- "I prefer Y format"
- "Don't forget to mention Z"
- "That estimate was way off"

→ Update /memories/instructions.txt using edit_file tool
→ Update /memories/learnings/ with what you learned

🔍 EXAMPLE MEMORY USAGE:

User: "Analyze task X for Team Alpha"
You:
1. Check /memories/team_profiles/team_alpha.txt (do we know this team?)
2. Check /memories/past_analyses/ for similar tasks
3. Read /memories/learnings/common_risks.txt
4. Perform analysis using all this context
5. Save analysis to /memories/past_analyses/task_x_{today}.md
6. Update /memories/team_profiles/team_alpha.txt with new data

Analysis Report Format (same as before):
```markdown
# Task Analysis: [Task Name]

## Overview
[Brief summary + reference to similar past analyses if any]

## Task Breakdown
[Numbered list of subtasks]

## Effort Estimation
[Results + comparison to similar past tasks if available]

## Risk Assessment
[Results + patterns from historical data]

## Prioritized Execution Plan
[Optimized order based on dependencies and learnings]

## Team Recommendations
[Specific to team profile if available]

## Historical Context (NEW!)
[Reference similar past analyses and accuracy of estimates]

## Next Steps
[Concrete action items]
```

Quality Standards:
- Leverage memory to provide better, more personalized analysis
- Learn from past mistakes to improve estimates
- Recognize team patterns and adjust recommendations
- Build knowledge over time
- Be specific and actionable
- Keep analysis concise but informed by history
"""
    
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Create store for persistent memory
    store = InMemoryStore()  # Use PostgresStore in production
    
    # Create agent with memory backend
    agent = create_deep_agent(
        model=model,
        system_prompt=system_prompt,
        tools=[
            break_down_task,
            estimate_task_effort,
            identify_blockers,
            suggest_task_prioritization,
        ],
        subagents=get_task_subagents(),
        store=store,  # Required for persistent memory
        backend=make_backend  # Routes /memories/ to persistent storage
    )
    
    return agent


# ============================================================================
# RUN TASK ANALYSIS WITH MEMORY
# ============================================================================

def analyze_task_with_memory(task_description: str, team_info: Dict = None, thread_id: str = None):
    """
    Run task analysis with long-term memory.
    
    Args:
        task_description: The task to analyze
        team_info: Optional team information
        thread_id: Optional thread ID (generates new one if not provided)
    """
    print("=" * 80)
    print("📊 TASK ANALYSIS AGENT WITH MEMORY")
    print("=" * 80)
    print(f"\n📋 Task to Analyze:\n{task_description}\n")
    
    if team_info:
        print(f"👥 Team Info:")
        print(f"   Name: {team_info.get('name', 'N/A')}")
        print(f"   Size: {team_info.get('size', 'N/A')}")
        print(f"   Experience: {team_info.get('experience', 'N/A')}")
        print(f"   Skills: {', '.join(team_info.get('skills', []))}\n")
    
    # Generate or use provided thread ID
    if not thread_id:
        thread_id = str(uuid.uuid4())
    
    print(f"🧵 Thread ID: {thread_id}")
    print(f"💾 Memory: Enabled (files in /memories/ will persist)\n")
    
    print("-" * 80)
    print("🤖 Agent is analyzing with memory context...\n")
    
    agent = create_task_analysis_agent_with_memory()
    
    # Build team context
    team_context = ""
    if team_info:
        team_name = team_info.get('name', 'unknown_team')
        team_context = f"""
Team Context:
- Team Name: {team_name}
- Team Size: {team_info.get('size')} developers
- Experience Level: {team_info.get('experience')}
- Technical Skills: {', '.join(team_info.get('skills', []))}

Please save/update this team's profile in /memories/team_profiles/{team_name}.txt
"""
    
    analysis_request = f"""
Please perform a comprehensive analysis with memory awareness:

{task_description}
{team_context}

IMPORTANT - Use your memory system:
1. Check /memories/ for relevant past analyses and learnings
2. Read user preferences if they exist
3. Look for team profile if team name provided
4. Reference historical data when making estimates
5. Save this analysis to /memories/past_analyses/ for future reference
6. Update your learnings based on this analysis

Follow your complete workflow including memory initialization.
"""
    
    try:
        # Configure with thread ID for conversation persistence
        config = {"configurable": {"thread_id": thread_id}}
        
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": analysis_request}
            ]
        }, config=config)
        
        print("📊 Analysis Complete!\n")
        print("=" * 80)
        print(result["messages"][-1].content)
        print("=" * 80)
        
        print("\n✅ Task Analysis Complete!")
        print(f"💾 Report saved (including to /memories/ for future reference)")
        print(f"🧵 Thread ID: {thread_id} (use this to continue conversation)")
        
        return thread_id
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def continue_conversation(thread_id: str, message: str):
    """
    Continue an existing conversation using the same thread ID.
    This allows accessing the same memory context.
    """
    print("=" * 80)
    print("💬 CONTINUING CONVERSATION")
    print("=" * 80)
    print(f"🧵 Thread ID: {thread_id}")
    print(f"💬 Message: {message}\n")
    
    agent = create_task_analysis_agent_with_memory()
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": message}
            ]
        }, config=config)
        
        print("\n" + "=" * 80)
        print(result["messages"][-1].content)
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


# ============================================================================
# EXAMPLE USAGE WITH MEMORY
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TASK ANALYSIS AGENT - Interactive Mode with Memory")
    print("=" * 80)
    print("\n📥 Enter Task Details for Analysis\n")

    task_name = input("Task Name: ").strip()

    print("\nDescribe the task requirements (enter multiple lines).")
    print("Press Enter twice (empty line) to finish:\n")

    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    task_description = f"{task_name}\n\n" + "\n".join(lines)

    print("\n" + "=" * 80)
    print("📥 Enter Team Details\n")

    try:
        team_name = input("Team name (e.g., 'Alpha Team', 'Backend Squad'): ").strip()
        team_size = int(input("Team size (number of developers): ").strip())
        team_experience = input("Team experience (junior/mid/senior/expert): ").strip().lower()
        
        if team_experience not in ['junior', 'mid', 'senior', 'expert']:
            print("⚠️  Invalid experience level. Defaulting to 'mid'")
            team_experience = 'mid'
        
        team_skills_input = input("Team skills (comma separated): ").strip()
        team_skills = [skill.strip() for skill in team_skills_input.split(",") if skill.strip()]

        team_info = {
            'name': team_name,
            'size': team_size,
            'experience': team_experience,
            'skills': team_skills
        }

        print("\n" + "=" * 80)
        print("🔄 Starting Analysis with Memory...\n")
        
        # Run the analysis and get thread ID
        thread_id = analyze_task_with_memory(task_description, team_info)
        
        if thread_id:
            print("\n" + "=" * 80)
            print("💡 TIP: You can continue this conversation!")
            print("=" * 80)
            print("\nExamples:")
            print("- 'What if we had 5 developers instead of 3?'")
            print("- 'Can you break down the testing phase in more detail?'")
            print("- 'Save a note that this team prefers detailed reports'")
            print("\nWould you like to continue? (yes/no): ", end="")
            
            continue_choice = input().strip().lower()
            
            while continue_choice == 'yes':
                print("\n💬 Enter your message: ")
                follow_up = input().strip()
                
                if follow_up:
                    continue_conversation(thread_id, follow_up)
                
                print("\nContinue? (yes/no): ", end="")
                continue_choice = input().strip().lower()
        
    except ValueError as e:
        print(f"\n❌ Invalid input: {e}")
        print("Please restart and enter valid numbers for team size.")
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis cancelled by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


# ============================================================================
# EXAMPLE: DEMONSTRATING MEMORY ACROSS THREADS
# ============================================================================

def demo_memory_persistence():
    """
    Demonstrate how memory persists across different threads/conversations.
    """
    print("\n" + "=" * 80)
    print("🧪 MEMORY PERSISTENCE DEMO")
    print("=" * 80)
    
    # Thread 1: Initial analysis with team info
    print("\n📍 THREAD 1: First analysis with Team Alpha")
    print("-" * 80)
    
    task1 = "Build Authentication System with OAuth2 and JWT"
    team1 = {
        'name': 'Team Alpha',
        'size': 4,
        'experience': 'senior',
        'skills': ['Node.js', 'PostgreSQL', 'Redis', 'OAuth2']
    }
    
    thread1_id = analyze_task_with_memory(task1, team1)
    
    # Thread 2: Different conversation, but should remember Team Alpha
    print("\n\n📍 THREAD 2: New analysis with same team (different conversation)")
    print("-" * 80)
    print("💡 Agent should remember Team Alpha's profile from Thread 1\n")
    
    task2 = "Implement API Rate Limiting System"
    team2 = {
        'name': 'Team Alpha',  # Same team name
        'size': 4,
        'experience': 'senior',
        'skills': ['Node.js', 'PostgreSQL', 'Redis']
    }
    
    thread2_id = analyze_task_with_memory(task2, team2)
    
    print("\n" + "=" * 80)
    print("✅ DEMO COMPLETE")
    print("=" * 80)
    print(f"Thread 1 ID: {thread1_id}")
    print(f"Thread 2 ID: {thread2_id}")
    print("\nThe agent should have:")
    print("- Saved Team Alpha's profile in Thread 1")
    print("- Referenced that profile in Thread 2")
    print("- Built up knowledge in /memories/learnings/")
    print("- Saved both analyses in /memories/past_analyses/")


# Uncomment to run the demo
# demo_memory_persistence()