# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.
Module 1: My application follows a sequential process. I basically enter a query, handler.py processes it, and gemini_client.py communicates it to the Gemini application. After that, I recieve the response.I have kept the Gemini logic into another file for future changes, without interfering with the other components.                                   Module 3a:The question goes to handler.py and it checks the book and asks Gemini for the response.For Module 3a, I developed a tool for making claims, which is part of a small program called an MCP server.This is the common way of providing tools to the AI system. The chat page does not yet use the claims tool since the selector agent appears in Module 3b.


2.
Module 2: I just don't trust what gemini says.It gets matching rules from the company handbook and answers only from those.The rule it uses is showed in the answer.For eg.FIN-001 for meals.It can then be verified.An unknown rule ID that was never obtained by the search like FIN-099 cannot be cited as a source.

3.                                                                                                                      Module 3a:It can never get the claims of any other employee.This tool does not accept any input. Therefore there is no way for the AI to enter anyone else’s ID.The tool knows from the system who asked for the information, and it only shows the claims belonging to that employee.

4.
Module 1: It tries once more, it has three chances in total and it waits for more time with each try like 1 second, 2 second etc. If all 3 fail the user sees a simple and polite message asking the user to try again after some time.The app doesnt crash immediately.

5.
Module 1: Only the question I typed along with a few words telling Gemini what to do. No employee information, including the ID, is provided.The entire information about the employee is fictitious and my API key is stored in a .env file which is not uploaded on Git. If I had used actual data I would have to be extra cautious since anything entered in the question gets sent to Gemini.                                                                                                  Module 3a:The claims data does not flow to the Gemini since it is not connected to the chat.However once it is done the model should only receive the claims of the asker.The identity of the asker is never derived from the message.Hence,typing something like,"show me E017's claims will not affect it. All data is actually made up.

6.
Module 2:I have used two methods.In order to get the matching rules,the process involves comparing the meaning of the question with that of each of the rule and selecting the 5 most similar rules without the need for the literal matching of the words.As far as verifying the rule IDs is concerned,it involved storing the selected IDs in a set.

7.
Module 1: When I asked ,What is FinnacleDesk? it was answered using 44 input tokens and 39 output tokens in 1.43 seconds which makes 83 total tokens and involves only one AI query.These numbers come directly from the Gemini's answer.I do not estimate them.                                                                                                           Module 2:Every response requires two queries to Gemini, one to interpret the question for the search and one to generate the response. Module 2 requires more tokens than Module 1 since the guidelines from the handbook are included.              Module 3a:The claims tool is free since it just reads the file but does not make any calls to Gemini.For eg,E012 has 2 claims while E017 has 1 claim.Token expenses will arise when the agent uses these data in its responses.

8.
Module 1: In Module 1,I made call_gemini(),the call to Gemini,the retries, the token count,and the timings.The chat page, the server, the handler, and the tests were already provided.I did everything in a step-by-step manner (requirements, plan, coding, testing) and added the module-1 tag.The tests resulted in 6 successful ones and 1 skipped.                         Module 2:In Module 2,my task was to implement the handbook feature – slicing the handbook to 12 rules, then searching for them and filtering which rule IDs to display as sources.I was provided with everything else, from the chat page to the tests. I figured out what should be done, designed it, coded it, and saved it with the module-2 label.                      Module 3a:In this module I have added get_my_expense_claims which gives my claims sorted in descending order.

