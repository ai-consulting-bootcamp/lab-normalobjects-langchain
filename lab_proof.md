# NormalObjects — LangChain lab proof

## Implementation
[Python code](normalobjects_langchain.py)

Four custom tools are available. The agent chooses which tools to
call based on the complaint, then uses their results in its response.

## Example input
The electricity flickers whenever a portal opens in my kitchen.
What do the Hawkins records say, and what does the party recommend?

## Execution evidence
[Recorded run: tool results, usage summary and final answer](lab_run.txt)

## Limitation observed
In an earlier run, the agent added advice about walkie-talkies and
attributed it to Mike, although the tool had not returned that advice.

I, Angello, not ChatGPTY,  updated the system prompt to prohibit unsupported character
attributions and to label the agent's own creative suggestions.
This reduces the risk but does not guarantee factual grounding.

## Environment issue
Windows Application Control blocked the meteorjson dependency.
I ran the lab in Ubuntu WSL with a separate Linux virtual environment, according to ChatGPT suggestions


## Jokes
The fictive weather forecast is a joke, so i do this because humor is the utimate form of intelligence, and doing prescribed lab work is boring