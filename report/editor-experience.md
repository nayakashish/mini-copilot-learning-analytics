# Editor experience

This file was edited as I did the coding task live in the editor. I did ast-4 first, then letter-10. I wrote the same coding task [average_columns.py](./average_columns.py) for both models and noted the experience. 

Rules for both runs: I typed everything myself, only took a suggestion if it
was what I was going to type, and restarted the server before each run so each
had its own log.

## ast-4

- Speed: It was pretty fast, I didn't have to wait often or never thought to wait for the model. But sometimes it just doesn't suggest anything, which is when I just continued to type.
- Useful suggestions:
  - it suggested useful imports at the top
  - line 6 (`with open(path) as f:`) was very easy to write with suggestions
  - most of line 26 (` if len(sys.argv) != 2:`) was easy to write. Only the `!= 2` part was fully typed by me
- Annoying suggestions:
  - it gave me `list_of_namedtuple_to_list_of_dict` when I was typing list, which is a very broken suggestion
  - it doesn't always suggest braces or colons, though I feel it should be
  - Sometimes after a closing brace the top suggestion was another closing brace `))`, even if there was no double opening brace. Then it gets in a loop of continually suggesting a closing brace so the text would be `))))))`

- General Notes:
  - Sometimes directly after suggesting a completion and I accepted it, it would not suggest the next token
  - I expected line 25 to be an easy suggestion for the model, but it did not suggest anything after the ==
  - It was not difficult to type out the average_columns python file and the system could properly suggest tokens pretty well. It was common for me to move to second or third ranked suggestions though.
  - The editor tabbing is not simple to use, I can't un-tab easily, so I might add that as well. 
  - The model was not good at suggesting names of variables that I had just defined. Such as totals and counts variables, when starting to type it, the model would not often suggest the finished word. An improvement could be for the model to also have a session context somehow. 


## letter-10

- Speed: Seemed just as fast as the ast-4 model, but not half as accurate suggestions. 
- Useful suggestions:
  - Single characters are often well suggested
  - closing braces and punctuation are common top suggestions
- Annoying suggestions:
  - 'with open' suggested "opend, opent, openSSL, openssl, and opena"
  - after with open(path it suggested paths rather than close brace.
  - it gives some random words sometimes which I feel are not common words
- General Notes:
  - It barely ever suggested useful suggestions expect for very common characters like braces and colons. 
  - I had thought that a letter model would be able to suggest pretty well if the word was mid-typed, however this model would not suggest anything useful
  - Almost the entirety of the average_columns.py file was typed by me and not assisted by the model.

## Numbers

After adding my notes above I pulled the logs by running the editor_stats.py file on the logs and put them in [stats.csv](../results/editor/stats.csv). The logs gave me the following statistics from these two editing sessions: 

| Measure | ast-4 | letter-10 |
|---|---|---|
| Times the model was asked | 650 | 551 |
| Showed suggestions | 440 (68%) | 313 (57%) |
| No suggestion | 210 (32%) | 238 (43%) |
| Accepted | 89 | 51 |
| Accept rate (of lists shown) | 20.2% | 16.3% |
| Accepted at rank 1 / 2 / 3 / 4 / 5 | 70 / 13 / 4 / 0 / 2 | 30 / 13 / 5 / 2 / 1 |
| Keystrokes saved | 250 | 119 |
| Median server time (ms) | 25 | 12 |

## Which one I would keep
I would keep the ast-4 model as it was able to predict words accurately and consistently. The letter-10 model was rarely able to predict my next words and did not assist very well. 

After completing the task with ast-4 the letter-10 model felt like quite a step down. With most suggestions being rare words or characters and the model not predicting the words as well as ast. 

Neither model makes it super efficient and are very accurate with predictions from my brief assessment, however the ast-4 model definitely performs better than the letter-10 model. 

## What's missing?

A few features missing that would make the experience better include:
 - The closing bracket loop resolved so closing braces aren't suggested unless its actually needed
 - Since tab accepts the suggestion, the editor can't indent or un-indent which is a very used feature for python especially. Need to remap tab to something else or give an alternative so indenting is still possible. 
 - Names that were just defined have a very low chance of coming up in suggestions unless its a very common name in the training data. Functionality that allows the model to suggest words from the local file would improve the experience. 
 - Sometimes there are no suggestions at all, and I haven't been able to isolate why this happens or when. Need to look into this further for resolving or improving the experience in this area. 
 - If the editor could show stats of the model as the user is typing it would improve the experience to understand how the model works or what accuracy percentages it is currently working with for the words it is getting. 