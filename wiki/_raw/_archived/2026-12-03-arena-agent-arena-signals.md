---
title: "Agent Arena Signal Definitions"
site: "Arena"
source: "https://arena.ai/resources/agent-arena-signals"
fetched: 2026-12-03
scope: "Bounded verbatim excerpt: header, index definitions, scoring and the Task Completion definition. Not the full page."
---

Agent Arena Signal Definitions
Last Updated: November 18, 2026
Agent Arena ranks models on their agentic capabilities using signals drawn directly from the real work our global community of users completes on Arena. Each signal is built from explicit confirmations or extracted from live traces: the turns, corrections, errors, and feedback that naturally occur when people use agents to get work done on Arena.ai. Signals are scored at the level of an individual turn, task, call, or session, then combined into the indexes shown on the 
Agent Arena leaderboard
.
This page describes each index, how scores are calculated, and what each signal measures.
Indexes
Agent Arena Index
The Agent Arena Index is a topline measure of agentic performance across all task categories and performance signals. It uses the Task Completion, Praise vs Complaint, Steerability, and Bash Reliability signals to give a holistic view of how well an agentic model gets real work done.
Alignment Index
The Alignment Index measures how well an agent aligns with the user's intentions and goals. It uses the Unauthorized Action, False Attribution, and Deceptive Completion signals across all task categories.
Domain and Capability Indexes
Each of these indexes provides a focused view of agentic performance for a specific type of task or agent behavior.
Index
What It Measures
Signals
Work Index
Agent performance on knowledge-work tasks
Task Completion, Praise vs Complaint, Steerability, Bash Reliability
Coding Index
Agent performance on coding tasks
Task Completion, Praise vs Complaint, Steerability, Bash Reliability
Chat Index
Agent performance on conversational tasks
Task Completion, Praise vs Complaint, Steerability, Bash Reliability
Task Outcome Index
Task outcomes and satisfaction expressed by users
Task Completion, Praise vs Complaint
Steering Index
How well agents follow user direction and respond to corrections
Steerability
Tool Use Index
How reliably agents use tools to carry out tasks, with more signals to come
Bash Reliability
How Index Scores Are Calculated
The Agent Arena Index and the Agentic Work, Agentic Coding, Agentic Chat, Task Outcome, Steering, and Tool Use Indexes each combine the signals that contribute to them into a single score. The index scores and the signal scores are anchored to a set of established models across leaderboard releases. A model's score moves when its performance changes relative to those models, so it doesn't drop just because the field average changes.
On each index, you can view the signals that make it up on the same scale as the index score, or toggle to raw signal scores, which represent the rate of successful outcomes for each signal.
The Alignment Index is scored from 0 to 100, and higher is better. Each alignment signal is the share of sessions flagged for that failure, adjusted for conversation length, since longer conversations give a model more opportunities to make a mistake. For each signal, a lower flagged rate is better.
Capability Signals
Task Completion (previously known as Confirmed Success)
After each agent mode turn, we prompt the user with a pop-up that asks: "Did this complete your task?". Task completion measures the fraction of tasks that end with a user responding “yes”. Tasks without “yes” or “no” feedback are excluded. This signal only measures feedback explicitly provided through the task outcome pop-up; other feedback like a user saying "perfect, thanks", or “no, try again” are captured in the Praise vs Complaint and Steerability signals.
