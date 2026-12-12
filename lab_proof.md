# Lab 8.1 Proof: NormalObjects — Creative Complaint Handler (LangChain)

## 1. Code & Supporting Files
- **Agent & Tracker Implementation:** [normalobjects_langchain.py](./normalobjects_langchain.py)
- **Stack:** Python, `langchain` (`create_agent`), `langchain-openai` (`ChatOpenAI`, `gpt-4o-mini`, `temperature=0.7`), `python-dotenv`

## 2. Sample Run Input
**Complaint Tested:**
> "Why do creatures and power lines react so strangely together?"


## 3. Evidence Produced (Execution Trace & Tool Usage Stats)

COMPLAINT: Why do creatures and power lines react so strangely together?

--- Execution Trace (Tools Called) ---
  -> Tool: check_hawkins_records | Args: {'query': 'power lines'}
  -> Tool: gather_party_wisdom | Args: {'question': 'Why do creatures and power lines react strangely together?'}
  -> Tool: consult_demogorgon | Args: {'complaint': 'Why do creatures react strangely to power lines?'}

=== TOOL USAGE ANALYSIS ===
Total tool calls: 12
Tool usage counts: {'consult_demogorgon': 4, 'check_hawkins_records': 4, 'cast_interdimensional_spell': 0, 'gather_party_wisdom': 4}
Most used tool: consult_demogorgon

Tool chaining patterns by complaint:
1. [Why do demogorgons sometimes eat people and s...] => consult_demogorgon -> check_hawkins_records -> gather_party_wisdom
2. [The portal opens on different days—is there a...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon
3. [Why can some psychics see the Downside Up and...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon
4. [Why do creatures and power lines react so str...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon


## 4. Final Agent Output
-- Final Response ---
Ah, the curious case of creatures and power lines! Let’s dive into this electrifying mystery by weaving together insights from Hawkins' historical records, the D&D party, and even the Demogorgon.

### Hawkins Historical Records
While the records didn’t provide specific insights about power lines, they did hint at a pattern of unexplained phenomena in Hawkins. This suggests that the area is a hotspot for strange interactions. Power lines often serve as conduits for electromagnetic energy, which might amplify or destabilize the already chaotic energies that permeate the Upside Down.

### Wisdom from the D&D Party
Gathering around a table of half-eaten pizza and dice, our intrepid party members shared their thoughts. Mike noted the difficulty of pinpointing the root cause, while Dustin emphasized the need for more information. Lucas suggested they think critically about their experiences, and Will hinted that consulting other sources might shed light on the matter. Their collective wisdom suggests that the connection may not be purely physical; it could also involve emotional or psychic elements that resonate differently with creatures from the Upside Down.

### The Demogorgon’s Perspective
In the twisted logic of the Upside Down, the Demogorgon chimed in with a cryptic sound that seemed to imply a connection to the nature of time itself. It hinted that temporal dynamics in the Upside Down differ significantly from our own realm. This may mean that when creatures encounter power lines, the electromagnetic fields may distort their perception or abilities, causing unpredictable reactions.

### Conclusion
In summary, the strange reactions between creatures and power lines can be attributed to a mix of electromagnetic anomalies, the peculiar temporal dynamics of the Upside Down, and the emotional or psychic influences at play. Perhaps the next time you see a creature near a power line, just remember: it might be as confused by that buzzing current as we are by their very existence!


## 5. Failure / Limitation Observed
Failure / Limitation: check_hawkins_records uses exact substring matching (if key in query.lower()) against four keys (portal, monsters, psychics, electricity). When the agent searched query='power lines' (and 'demogorgon feeding behavior' on Complaint 1), neither key matched, causing fallback responses; additionally, cast_interdimensional_spell was never invoked (0 calls) across all four "why/schedule" complaints.



# here are rest 3 tested outputs:
Initialized 4 creative tools:
  - consult_demogorgon: Get the Demogorgon's perspective on a complaint about the Upside Down....
  - check_hawkins_records: Search Hawkins historical records for factual patterns and past anomal...
  - cast_interdimensional_spell: Suggest creative interdimensional spells or unconventional fixes for a...
  - gather_party_wisdom: Ask the D&D party (Mike, Dustin, Lucas, Will) for their collective wis...

Testing agent with all 4 sample complaints...

======================================================================
COMPLAINT: Why do demogorgons sometimes eat people and sometimes don't?
======================================================================

--- Execution Trace (Tools Called) ---
  -> Tool: consult_demogorgon | Args: {'complaint': "Why do demogorgons sometimes eat people and sometimes don't?"}
  -> Tool: check_hawkins_records | Args: {'query': 'demogorgon feeding behavior'}
  -> Tool: gather_party_wisdom | Args: {'question': "Why do demogorgons sometimes eat people and sometimes don't?"}

--- Final Response ---
Ah, the perplexing appetite of demogorgons! A question that dances in the shadows of their eerie existence. Let’s unravel this conundrum with insights from our various sources.

**1. The Demogorgon’s Perspective:** 
When asked about why they sometimes eat people and sometimes don’t, the Demogorgon responded with a tilt of its head, indicating a certain confusion. It hinted that perhaps our understanding is too constrained by three-dimensional thinking. This could imply that their motivations might be influenced by factors beyond mere hunger—perhaps strategic choices or even a different perception of existence.

**2. Hawkins Historical Records:** 
While the records didn’t provide a detailed account of demogorgon feeding behavior, they noted an array of unexplained anomalies in Hawkins. This suggests that the demogorgon’s actions may be influenced by the chaotic energy of the Upside Down itself. Their feeding patterns might be less about hunger and more about environmental cues, emotional states of nearby humans, or even the presence of other entities.

**3. Insights from the D&D Party:** 
The party had a thoughtful discussion, with Mike expressing that it's a tough question and Dustin emphasizing the need for more information. Lucas and Will hinted at the possibility of consulting additional sources. This indicates that the demogorgon’s behavior might not be as straightforward as it seems; it could be influenced by factors like fear, territoriality, or even a need to establish dominance in a given moment.

**Conclusion:** 
Combining these perspectives, it seems that the demogorgon’s choice to eat—or not eat—humans may hinge on a complex interplay of instinct, situational context, and the chaotic nature of the Upside Down. They might not always be hungry in the traditional sense, or their motivations could be shrouded in the very mysteries of their interdimensional existence. 

So, the next time you wonder about a demogorgon’s dining habits, remember: it’s not just about appetite; it’s about the chaos of existence itself!


======================================================================
COMPLAINT: The portal opens on different days—is there a schedule?
======================================================================

--- Execution Trace (Tools Called) ---
  -> Tool: check_hawkins_records | Args: {'query': 'portal schedule'}
  -> Tool: gather_party_wisdom | Args: {'question': 'Do you think the portals open on a schedule?'}
  -> Tool: consult_demogorgon | Args: {'complaint': 'Why do the portals open on different days?'}

--- Final Response ---
Ah, the great mystery of the portal schedule—an enigma wrapped in a riddle and sprinkled with a dash of Upside Down chaos! Let’s unravel this together.

### Hawkins Historical Records
The records reveal that portals have indeed opened on various dates without a discernible schedule. Factors like weather conditions, electromagnetic activity, and other unknown elements seem to play a role in their unpredictable nature. So, if you’re hoping for a calendar, you might be out of luck!

### Insights from the D&D Party
Gathering wisdom from our intrepid adventurers, Mike shared that portals tend to emerge near strong emotional events or significant electromagnetic disturbances. Dustin added that there might be a pattern associated with the Mind Flayer’s activities. So, if you want to be on the lookout, keep an eye on the local emotional climate and the activities of shadowy entities!

### The Demogorgon's Perspective
When I consulted the Demogorgon, it tilted its head in confusion at the very notion of a schedule. Its alien logic seems to suggest that thinking in terms of time and days might be too linear for the complexities of interdimensional chaos. Perhaps the portals operate on a different plane of understanding, one that doesn't conform to our human schedules.

### Conclusion
In summary, there is no official portal schedule, and the factors influencing their opening are as varied as the Upside Down itself. If you're keen on catching a glimpse, consider tuning into the emotional vibes and any strange electromagnetic occurrences around Hawkins. Just remember: unpredictability is the name of the game!


======================================================================
COMPLAINT: Why can some psychics see the Downside Up and others can't?
======================================================================

--- Execution Trace (Tools Called) ---
  -> Tool: check_hawkins_records | Args: {'query': 'psychics'}
  -> Tool: gather_party_wisdom | Args: {'question': "Why can some psychics see the Downside Up and others can't?"}
  -> Tool: consult_demogorgon | Args: {'complaint': "Why can some psychics see the Downside Up and others can't?"}

--- Final Response ---
Ah, the enigma of psychic perception in the Downside Up! Let’s untangle this mystery with insights from our various sources.

### Hawkins Historical Records
The records reveal that psychic abilities are a mixed bag—each psychic has a unique set of talents. Some may excel at moving objects, while others have a knack for seeing visions of the future. This inconsistency suggests that not all psychics are created equal, and their abilities can vary significantly based on their personal experiences, training, and perhaps even their emotional states.

### D&D Party Wisdom
When we turn to our intrepid D&D party (Mike, Dustin, Lucas, and Will), they provide a more emotional perspective. Mike notes that Eleven's powers appear closely tied to her emotional state, indicating that a psychic's ability to connect with the Downside Up might depend on their mental and emotional well-being. Dustin adds that these powers are also limited by physical and mental energy, suggesting that some psychics might simply lack the necessary stamina to tap into such a chaotic dimension.

### Demogorgon’s Perspective
Now, let’s add a sprinkle of the Demogorgon’s alien wisdom. When confronted with the question of psychic perception, it seems perplexed. The Demogorgon hints that perhaps our understanding is constrained by our three-dimensional thinking. This suggests a more complex interaction between psychics and the multiverse, where dimensions may intertwine in ways that our linear minds struggle to comprehend.

### Conclusion
So, why can some psychics see the Downside Up while others can’t? It’s a combination of:
1. **Unique Abilities**: Each psychic has different strengths and weaknesses.
2. **Emotional and Physical State**: The emotional health and energy levels of psychics play a crucial role in their capabilities.
3. **Dimensional Complexity**: The interaction between the psychic and the multiverse is more intricate than we can fully grasp.

In summary, it’s a multifaceted puzzle, much like the Downside Up itself—mysterious, chaotic, and endlessly intriguing!


# Again

======================================================================
=== TOOL USAGE ANALYSIS ===
======================================================================
Total tool calls: 12
Tool usage counts: {'consult_demogorgon': 4, 'check_hawkins_records': 4, 'cast_interdimensional_spell': 0, 'gather_party_wisdom': 4}
Most used tool: consult_demogorgon

Tool chaining patterns by complaint:
  1. [Why do demogorgons sometimes eat people and s...] => consult_demogorgon -> check_hawkins_records -> gather_party_wisdom
  2. [The portal opens on different days—is there a...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon
  3. [Why can some psychics see the Downside Up and...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon
  4. [Why do creatures and power lines react so str...] => check_hawkins_records -> gather_party_wisdom -> consult_demogorgon
(base) (.venv) PS C:\Users\deuts\Documents\AI-AA\lab-8.1-normalobjects-langchain> 