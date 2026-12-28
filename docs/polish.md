# Polish

Minor findings and shortened labels to settle in phase 7, before phase 8 reviews the final text.

- [ ] Drama editor settings (exe:80108028..80108048): Type, Name, Area, Game, Next are cut to the four-letter slots; the glossary wants Content, Title, Background, Theme. Widen the slots.
- [ ] Lab options (0051/0/3/0/5@4): "Greater Craymel FX" stands for Greater Craymel Animations; the box holds 18 characters.
- [ ] Face Drama search (0054/1/0/0/3@4, 0054/1/3/0/0@4): "Show What I Rated" stands for "Show dramas I have voted on"; the box holds 18.
- [ ] Editor words (12 characters): exe:800E5170 "Sleep (Shut)" (asleep, mouth closed), exe:800E4D50 "Sound Text" (sound effect panel), exe:800E5224/5230 "Adult Man/Woman" (middle-aged).
- [ ] exe:800104CC "Add the bookmark where?": "Where would you like to add the bookmark?" if the row can grow.
- [ ] Choices of 30 characters: 30640:43 "Aim Craymel Artes at Kiefer" stands for "Threaten Kiefer with Craymel Artes".
- [ ] Lab panel 0011/0/46: "mv" stands for "moves" in a 12 px cell; widen the record in leaf 0010 (record 236).
- [ ] Lab panel 0011/0/48: "No" stands for 段 (stage) after the goal's arrow in a 12 px cell; widen its record for "Stage", or put "Stage" before the number.
- [ ] Lab results 0011/0/45: "Points" is squeezed into 24 px; widen its record if it is hard to read in the game.
- [ ] Buttons 0020/5: "Prev" stands for "Previous" in a 32 px image.
- [ ] Name-entry key help 0021#3478, #3c38, #3fd4: wording (Kanji, Keep, Range, Choose, Letters, Zone) depends on what the keys do once the keyboards type Latin letters.

## Story pass (codex, 2026-12-29)

Minor findings on the current text. Settle them in one go at the start of phase 7: apply (they fit 80 characters unless noted), or tick
with the reason. Then regenerate the chapters and re-review the changed ones (`tools/review.py`). Ticked lines end with the reason in
brackets; every open line is to be applied.

- [ ] 10020:28 - Ami politely thanks the villagers for taking them in - “Starting today” sounds translated and interrupts her cheerful greeting - “Thank you so much for taking us in!”
- [ ] 10050:79 - Ami bows briefly before leaving - “Just bow” suggests silence, but she apologizes at 10050:92 - “Bow a quick apology to Cress”
- [ ] 10070:27 - Ami wants Chester to get along with Cress and everyone else - “And not just Cress-san” lacks an antecedent on this branch - “You should try to get along with Cress-san and everybody else, too.”
- [ ] 10100:4 - Ami trails off mid-greeting - Splitting the final “n” from “-san” reads awkwardly and distracts from her surprise. - “Cre--ess... san...?”
- [ ] 10110:42 - Ami rejects Cress's generalization about city girls - “She lived in Euclid” unnecessarily narrows Ami's protest to Eliza and implies Eliza has moved away. Ami's own upbringing matters here too. - “It's got nothing to do with being from Euclid!”
- [ ] 10150:20 - Chester normally cheers Ami up, but something was different that time - “You were strange” sounds blunt for Ami's vulnerable recollection. - “just to cheer me up... That wasn't like you.”
- [ ] 10170:6 - Chester was chasing enormous prey - “Stupid-huge game” sounds awkward even for Chester's rough speech. - “I was chasin' somethin' real big in the woods, and it got dark on me.”
- [ ] 10180:7 - Ami refuses to believe Chester was among the attackers - “One of those who did it” weakens the adult Ami's hard, decisive delivery. - “But... I refuse to believe my big brother was one of them.”
- [ ] 10200:49 / 10202:44 - Ami quietly remarks on the lovely weather - The phrasing is slightly stiff for a child's wistful closing line. Keep both endings identical. - “I was just thinking how nice the weather is.”
- [ ] 10530:5 - Chester feels compelled to look after Suzu because she reminds him of Ami. “Must look out for her” sounds more like an obligation than an instinctive affection. Suggested EN: “Chester-san told her she reminds him of his sister. He cannot help worrying.”
- [ ] 10540:6 - Miguel announces Goli's return. “Your Uncle Goli” unnecessarily implies a family relationship. Suggested EN: “Uncle Goli is back from Euclid.”
- [ ] 10560:35 - Chester refuses financial assistance. “Any money from us” slightly obscures the distinction between charity and the wages discussed immediately afterward. Suggested EN: “He flatly refuses financial help, so there's no other way.”
- [ ] 10580:3 - Cress wonders whether Eliza really counted as his first girlfriend. The English hesitation sounds slightly awkward. Suggested EN: “My very first girlfriend--or was she?”
- [ ] 10590:120 - Cress clicks his tongue in frustration - “Tch” gives him Chester's signature roughness. A milder outburst would distinguish their voices. - “...Darn it.”
- [ ] 10600:2 - Cress ruefully recalls embarrassing himself in front of Ami - “It was the worst” sounds a little harsh for his affectionate recollection. - “Ami-chan only ever saw me making a fool of myself. How embarrassing.”
- [ ] 10620:47 - Ami protests that coming from Euclid isn't the reason - “She” narrows Ami's protest to Eliza, weakening the implication that Ami, too, comes from Euclid and likes Cress. - “It's not because you're from Euclid!”
- [ ] 10660:13 - Cress is delighted by the coincidence - “Fancy meeting you” sounds slightly knowing for his innocent greeting. - “Chester! What a coincidence! Are you out hunting?”
- [ ] 10692:55 - Chester winces at Tiger Blade hitting both extremes - “The crotch and the crown” sounds unusually literary for Chester’s spontaneous reaction. - “Ouch... Right in the crotch AND on top of his head...”
- [ ] 10693:3 - Cress charges in a fury over Chester’s betrayal - “Uoooooh!” reads awkwardly as an English battle cry. - “You betrayed me... You betrayed the village... Chester! Raaaagh!”
- [ ] 10730:14 - Mint politely asks where Cress wants to go - “Where to?” loses her characteristic formality and slight hesitation at the unexpected invitation. - “Where... would we be going?”
- [ ] 20030:49 - Lack of sleep is bad for Lilith's looks - "That's bad for your beauty" sounds stiff and weakens the irony of Stahn giving sleep advice. - "You need your beauty sleep, y'know."
- [ ] 20110:22 - Farah insists on complete fairness and leads Lilith onward - “Make this fair all the way” sounds stilted for Farah’s enthusiastic invitation - “Then let's make it a fair fight! This way!”
- [ ] 20130:11 - Reid marvels at the rapid exchange from the outset - “Goin' at it at a dizzyin' pace” trips over itself - “They're tradin' blows so fast I can barely keep up already!”
- [ ] 20130:118 - Lilith sheepishly returns immediately after Farah wishes to see her again - “Ummm...” could make the comic reappearance clearer - “Um... Me again.”
- [ ] 20172:83 - Dymlos recognizes that Cress has greater technical skill - “The more skilled swordsman” implies Lilith is also a swordsman, slightly undermining the ladle gag - “But alas, I can tell. That swordsman has the edge in skill.”
- [ ] 20220:25 - Lilith insists she worked hard to recall every detail - “Digging up those memories” sounds slightly stiff for her nervous cover story - “I had to rack my brain to get it just right, you know!”
- [ ] 30015:66 - Primula is outraged at Hyura's motive - “What an awful guy!” sounds mild after learning he risked the entire dorm to settle a rivalry - “You did all that just to see who's smarter!?”
- [ ] 30050:27 - The guard is startled to see Primula emerge from inside. - “Who are you!?” suggests he doesn't recognize the girl he just turned away. - “What the--!? How did you get in!? Wait a minute! Heeey...!”
- [ ] 30130:5 - That's what makes a true great detective - “A true great detective” sounds awkward in Primula's triumphant declaration. - “Now that's what being a great detective is all about!”
- [ ] 30140:73–74 - The exam leak is the central crime, with Keele's framing secondary - “The heart of this case... what carries the weight” makes Hyura's deduction unnecessarily cumbersome. - “In other words, the heart of this case...” / “...is the exam leak. Framing Keele was secondary.”
- [x] 30550:3 / 30560:3 - Honestly seek cooperation - “Ask to team up” suggests recruiting a partner, while Primula only asks for information about Jacko. - `Be honest and ask for help` [declined: 協力を申し出る is an offer to work together; "ask for help" was rejected by the batch review]
- [ ] 30570:59 / 30570:125 - Accuses Arthur of calling her forgetful and old - “Old geezer” sounds distinctly male, even for Primula's gangster act. - `Ya sayin' I'm some old bat who can't remember nothin'!? I'll smack ya!`
- [ ] 30590:67 - Lunaria expresses relief at Primula's timely arrival - “Just when I was in danger” sounds stiff for someone who has narrowly escaped death. - `You got here just in time! You really saved me!`
- [x] 30640:43 - Threaten Kiefer with Craymel Artes - “Aim” suggests preparing an attack, while the ensuing dialogue explicitly threatens him. - “Threaten with Craymel Artes” [same as the 30-character choice above]
- [ ] 30640:55 - Kiefer withdraws his demand for a kiss - “That's enough” can suggest the kiss has already begun, briefly confusing Primula's next line. - “Never mind, kitten.”
- [ ] 30640:66 - Kiefer says siding with Primula will make life more interesting - “Your side promises” sounds stiff after his shift to sincere, conversational speech. - “Playing on your side sounds a lot more fun than this dull life of mine.”
- [ ] 30810:26 - Argento emphatically agrees that Keele will be cleared - “Hmph, indeed!” sounds dismissive when he should be reassuring Primula to win her trust - “Indeed he is!”
- [ ] 30840:69 - Jacko wonders which captive to kill first - “Which one of ya should I do first?” introduces an unintended sexual ambiguity that distracts from Kiefer volunteering to die first - “Now, which one of ya should I finish off first? Heh heh heh!”
- [ ] 30840:136 - Kiefer admits his testimony alone carries little weight - “My testimony alone isn't very credible” sounds unusually clinical for his straightforward, sincere voice here - “Who's gonna take my word for it?”
- [ ] **30852:4** - Bewilderment escalating into panic as the wind catches the glider - “Huh-huh-huh-huhhh?” risks sounding like laughter before the scream. Suggested EN: “H-Huh? Wha-wha-wha-WHAT!?”
- [ ] **30893:20–21** - Keele repeats 立派 to turn praise for Primula's actions into recognition of her as a detective - “Splendidly” loses that small verbal echo. Suggested EN: “No. You did a great job.” / “You're a great detective, Primula!”
- [ ] 30896:2 - Primula's bewilderment at being healed - “Huh-huh-huh?” reads like laughter, and “like, totally” overplays the slang. - “...Huh? Wait, what!? My wounds are all healed!?”
- [ ] 30896:88 - Repaying Keele's kindness a year ago - “Paid you back for last year” can sound retaliatory, weakening the admission-fee callback. - “Looks like I returned the favor from last year! Now we're equals, right!?”
- [ ] 45010:9 - Leon remarks on the notebook's thickness - “That's one thick notebook” sounds unusually casual for Leon. - “Quite a thick notebook.”
- [ ] 51010:6 - Hamilt must have liked Meredy very much - “Must like” weakens the past-tense hint about Hamilt, despite “back then.” - “Hamilt must have liked Meredy very, very much, yes?”
- [ ] 54010:5 - Reid's choker is a memento of his late mother - “A keepsake from my mom” loses some of the poignancy of 形見 before the proposal conversation. - “...Oh. My mom left it to me.”
- [x] 62010:2 - Suzu is already asleep - The speaker guess assigns the sleeping sounds to Chat, who immediately complains about Suzu falling asleep. Attribute to Suzu. Suggested EN: “Zzz... zzz...” [the English is right; only the guessed label is wrong (tbl/speakers.tsv)]
- [x] 63030:16 - Arche declares Klarth the clear winner in a test of strength - The speaker guess incorrectly assigns the commentary to Klarth. Retain Arche’s sportscaster voice. Suggested EN: “When it comes to muscle, it's Klarth by a mile!” [the English is right; only the guessed label is wrong (tbl/speakers.tsv)]
- [ ] 63050:8 - Suzu confirms that the elements differ - The emphatic “Yes!” slightly weakens her characteristic deadpan delivery before Max's next question. Suggested EN: “Yes. They are different, are they not?”
- [ ] 64040:10 - Farah delivers her signature reassurance - Restore the exact capitalization of her recurring catchphrase. Suggested EN: “Yep! No problem, no problem!”
- [ ] 65010:4 - Rutee excuses herself - “'Scuse us” suggests someone leaves with her, muddying the subsequent four-way bill calculation. Suggested EN: “'Scuse me a sec.”
- [x] 65020:2 - Restaurant staff order Reid to wash dishes - The speaker guess assigns the reprimand to Reid himself. Attribute to restaurant staff. Suggested EN: “Come on, quit crying and wash those dishes! Nobody eats for free here!” [the English is right; only the guessed label is wrong (tbl/speakers.tsv)]
- [ ] 83070:10 - Reid assumes the leading man gets the leading role - Switching from Max's “star” to “hero” weakens the earlier casting joke - “Well, if I gotta... Guess the star gets to be the star after all, huh?”
- [ ] 83070:16 - Farah seeks agreement about Pigsy's perks - “Isn't it?” sounds disconnected from Reid's “Now that's more like it!” - “See? Told you!”
- [x] 90026:0 - Reid imagines three more heroines - Four explicit lines exceed the stated two-line limit. Suggested EN: `Reid's Imagination[n]Arche Style / Chelsea Style / Mary Style` [declined: a caption holds four lines of 32 (docs/boxes.tsv)]
- [x] 90034:0 - These two will never change - The `(lol)` occupies a third line. Suggested EN: `Looks like nothing will change[n]between these two, at least... (lol)` [declined: a caption holds four lines of 32 (docs/boxes.tsv)]
- [ ] 90063:3 - Keele reports that the newly renamed ship is running smoothly - Sentence-initial “That” obscures the running gag. Suggested EN: `All systems normal! All's well aboard That.`
- [x] 90082:0 - Meredy watches from behind a tree and misunderstands - The caption exceeds 80 characters and uses three lines. Suggested EN: `Meredy watched from behind a tree.[n]Looks like she got the wrong idea.` [declined: a caption holds four lines of 32 (docs/boxes.tsv)]
- [x] `0051/0/3/0/5@4` - Greater Craymel animations - “FX” obscures what the setting controls and departs from the full-name ruling - `Greater Craymel Animations` [same as the Lab options line above]
- [x] `0054/1/0/0/3@4`, `0054/1/3/0/0@4` - Show previously voted-on dramas - “Show What I Rated” blurs the distinction between voting and ratings established elsewhere - `Show Dramas I Voted On` [same as the Face Drama search line above]
- [x] `exe:800104CC` - Choose where to create a bookmark - “Add the bookmark where?” sounds awkward beside the other menu prompts - `Where should the bookmark go?` [same as the bookmark prompt line above]
- [x] `exe:800E5170` - Sleeping with mouth closed - “Sleep (Shut)” leaves unclear what is shut, particularly alongside the separate Sleep expression - `Sleep (Mouth Closed)` [same as the editor words line above]
- [ ] 0056/1/0/0/189@4–192@4, 203@4–204@4 - Actors credited with two roles - Parentheses differ from the slash convention at 167 and 170 and can suggest aliases. Standardize as "Max / Shadow", "Chat / Celsius", "Quickie / Undine", "Roen Lamoa / Gnome", "Efreet / Bob", "Sylph / Taste Master Number 1".
