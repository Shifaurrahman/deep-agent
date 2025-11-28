"""
Custom Task Analysis Agent for Your Use Case
Corrected version based on deepagents documentation
"""

import os
from typing import Dict, List, Literal, Optional
from dotenv import load_dotenv
from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI

load_dotenv()

# Verify API key is loaded
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found in .env file")


# ============================================================================
# YOUR CUSTOM TOOLS
# ============================================================================

def break_down_task(task_description: str, max_subtasks: int = 7) -> List[str]:
    """
    Break a complex task into manageable subtasks.
    
    Args:
        task_description: The main task to break down
        max_subtasks: Maximum number of subtasks (default: 7)
        
    Returns:
        List of subtasks
    """
    keywords = {
        'research': ['Gather information', 'Analyze data', 'Document findings'],
        'build': ['Design architecture', 'Implement core features', 'Test', 'Deploy'],
        'analyze': ['Collect data', 'Process data', 'Generate insights', 'Create report'],
        'implement': ['Plan approach', 'Write code', 'Test', 'Review', 'Deploy'],
        'e-commerce': ['Design database schema', 'Build product catalog', 'Implement cart system', 
                       'Integrate payment gateway', 'Create admin dashboard', 'Test and deploy']
    }
    
    task_lower = task_description.lower()
    subtasks = []
    
    for keyword, steps in keywords.items():
        if keyword in task_lower:
            subtasks.extend(steps)
            break
    
    if not subtasks:
        subtasks = [
            'Understand requirements',
            'Plan approach',
            'Execute implementation',
            'Review and test',
            'Document and deliver'
        ]
    
    return subtasks[:max_subtasks]


def estimate_task_effort(
    task_description: str,
    complexity: Literal["simple", "moderate", "complex", "very_complex"] = "moderate",
    team_experience: Literal["junior", "mid", "senior", "expert"] = "mid"
) -> Dict:
    """
    Estimate effort required for a task.
    
    Args:
        task_description: Description of the task
        complexity: 'simple', 'moderate', 'complex', 'very_complex'
        team_experience: 'junior', 'mid', 'senior', 'expert'
        
    Returns:
        Effort estimation with hours, days, and confidence level
    """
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
    """
    Identify potential blockers and dependencies.
    
    Args:
        task_description: Description of the task
        dependencies: List of dependencies
        
    Returns:
        List of potential blockers with severity and mitigation
    """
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
    """
    Suggest prioritization for a list of tasks.
    
    Args:
        tasks: List of tasks to prioritize
        criteria: 'value_and_effort', 'dependencies', 'risk'
        
    Returns:
        Prioritized tasks with reasoning
    """
    priority_order = []
    
    for i, task in enumerate(tasks):
        task_lower = task.lower()
        priority_score = 5
        
        # Foundation/core features get highest priority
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
# SUBAGENT CONFIGURATION
# ============================================================================

def get_task_subagents() -> List[Dict]:
    """
    Return specialized subagents for effort, risk, and prioritization work.
    
    Following best practices from deepagents documentation:
    - Clear, specific descriptions
    - Detailed system prompts with output format
    - Minimal, focused tool sets
    - Concise output requirements
    """
    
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
# CREATE YOUR TASK ANALYSIS AGENT
# ============================================================================

def create_task_analysis_agent():
    """
    Create a specialized task analysis agent.
    
    Note: create_deep_agent automatically includes:
    - TodoListMiddleware (provides write_todos tool)
    - FilesystemMiddleware (provides ls, read_file, write_file, edit_file)
    - SubAgentMiddleware (provides task delegation)
    
    So we don't need to manually add these middleware.
    """
    
    system_prompt = """
You are an Expert Task Analysis Agent specializing in breaking down complex projects into actionable plans.

Your Core Responsibilities:
1. Analyze tasks and projects thoroughly
2. Break them into clear, actionable subtasks
3. Estimate effort and timeline realistically
4. Identify potential blockers and dependencies
5. Suggest optimal prioritization
6. Create comprehensive execution plans

DELEGATION STRATEGY - IMPORTANT:
For complex analysis, ALWAYS delegate to your specialized subagents using the task() tool:
- effort_specialist: For time/effort estimates
- risk_analyst: For identifying blockers and risks
- prioritization_consultant: For determining execution order

This keeps your context clean and produces better results.

Your Workflow (ALWAYS FOLLOW THIS ORDER):

1. **Planning Phase** (use write_todos):
   - Create a TODO list outlining your analysis approach
   - Update it as you progress through each step
   - Example: write_todos(["1. Break down task", "2. Get effort estimate", "3. Analyze risks", ...])

2. **Task Breakdown**:
   - Use break_down_task(task_description) to decompose the main task into subtasks
   - Consider the specific requirements and context provided

3. **Effort Estimation** (DELEGATE to subagent):
   - Use: task(agent_name="effort_specialist", instructions="Estimate effort for: [task]. Team: [size], [experience level], Skills: [list]")
   - The subagent will return concise time estimates with confidence levels

4. **Risk Analysis** (DELEGATE to subagent):
   - Use: task(agent_name="risk_analyst", instructions="Identify blockers and risks for: [task description]. Consider: [specific concerns]")
   - The subagent will return top risks with mitigation strategies

5. **Prioritization** (DELEGATE to subagent):
   - Use: task(agent_name="prioritization_consultant", instructions="Prioritize these subtasks considering dependencies: [subtask list]")
   - The subagent will return optimized execution order with reasoning

6. **Synthesis & Report**:
   - Combine all findings into a comprehensive analysis
   - Use write_file(filename='task_analysis_[taskname].md', content='...') to save the report
   - Format using the markdown template below

Analysis Report Format:
```markdown
# Task Analysis: [Task Name]

## Overview
[Brief summary of the task and key objectives]

## Task Breakdown
[Numbered list of subtasks from break_down_task]

## Effort Estimation
[Synthesized results from effort_specialist subagent]
- Estimated timeline
- Confidence level
- Key assumptions

## Risk Assessment
[Synthesized results from risk_analyst subagent]
- Top risks with severity
- Mitigation strategies
- Ownership recommendations

## Prioritized Execution Plan
[Synthesized results from prioritization_consultant subagent]
- Task execution order (1-7 tasks)
- Reasoning for prioritization
- Dependencies noted

## Team Recommendations
[Specific guidance based on team size/experience/skills]
- Resource allocation
- Skill gaps to address
- Training needs

## Next Steps
[Concrete action items to begin execution]
1. [First action]
2. [Second action]
3. [Third action]
```

Quality Standards:
- Be specific and actionable
- Consider team experience and constraints
- Flag all assumptions clearly
- Provide alternatives when uncertain
- Keep analysis concise (under 1000 words total)
- Use subagents to keep YOUR context clean
"""
    
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # create_deep_agent automatically includes TodoListMiddleware, 
    # FilesystemMiddleware, and SubAgentMiddleware
    # We just need to provide our tools and subagents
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
    )
    
    return agent


# ============================================================================
# RUN TASK ANALYSIS
# ============================================================================

def analyze_task(task_description: str, team_info: Dict = None):
    """
    Run a complete task analysis.
    
    Args:
        task_description: The task to analyze
        team_info: Optional team information (size, experience, skills)
    """
    print("=" * 80)
    print("📊 TASK ANALYSIS AGENT")
    print("=" * 80)
    print(f"\n📋 Task to Analyze:\n{task_description}\n")
    
    if team_info:
        print(f"👥 Team Info:")
        print(f"   Size: {team_info.get('size', 'N/A')}")
        print(f"   Experience: {team_info.get('experience', 'N/A')}")
        print(f"   Skills: {', '.join(team_info.get('skills', []))}\n")
    
    print("-" * 80)
    print("🤖 Agent is analyzing... This may take a minute.\n")
    
    agent = create_task_analysis_agent()
    
    team_context = ""
    if team_info:
        team_context = f"""
Team Context:
- Team Size: {team_info.get('size')} developers
- Experience Level: {team_info.get('experience')}
- Technical Skills: {', '.join(team_info.get('skills', []))}
"""
    
    analysis_request = f"""
Please perform a comprehensive analysis of this task:

{task_description}
{team_context}

Follow your workflow exactly:
1. Create a TODO list (use write_todos)
2. Break down the task (use break_down_task)
3. Get effort estimates (delegate to effort_specialist)
4. Get risk analysis (delegate to risk_analyst)
5. Get prioritization (delegate to prioritization_consultant)
6. Synthesize findings and save report (use write_file)

Provide a thorough analysis considering the team's capabilities.
"""
    
    try:
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": analysis_request}
            ]
        })
        
        print("📊 Analysis Complete!\n")
        print("=" * 80)
        print(result["messages"][-1].content)
        print("=" * 80)
        
        print("\n✅ Task Analysis Complete!")
        print("💾 Report saved to file (check your working directory)")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 TASK ANALYSIS AGENT - Interactive Mode")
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
        team_size = int(input("Team size (number of developers): ").strip())
        team_experience = input("Team experience (junior/mid/senior/expert): ").strip().lower()
        
        if team_experience not in ['junior', 'mid', 'senior', 'expert']:
            print("⚠️  Invalid experience level. Defaulting to 'mid'")
            team_experience = 'mid'
        
        team_skills_input = input("Team skills (comma separated, e.g., React, Node.js, MongoDB): ").strip()
        team_skills = [skill.strip() for skill in team_skills_input.split(",") if skill.strip()]

        team_info = {
            'size': team_size,
            'experience': team_experience,
            'skills': team_skills
        }

        print("\n" + "=" * 80)
        print("🔄 Starting Analysis...\n")
        
        # Run the analysis
        analyze_task(task_description, team_info)
        
    except ValueError as e:
        print(f"\n❌ Invalid input: {e}")
        print("Please restart and enter valid numbers for team size.")
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis cancelled by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()