# Test Report

Provider: `groq` · Passed 12/12 (automatic keyword check - review manually)

| Type | Question | Expected | Actual | Top score | Grounded & correct |
|---|---|---|---|---|---|
| Factual | What is the last date to apply for undergraduate admission? | June 30 | The last date for undergraduate applications is June 30 every year. | 0.90 | ✅ |
| Factual | What is the annual tuition fee for B.Tech? | Rs 1,20,000 per year | The annual tuition fee for B.Tech is Rs 1,20,000 per year. | 0.74 | ✅ |
| Factual | What is the minimum attendance required? | 75% attendance | Students must have at least 75% attendance in each course to be eligible to sit for exams. | 0.67 | ✅ |
| Factual | What are the library timings? | 8 AM to 10 PM Mon-Sat; 9 AM to 5 PM Sunday | The library is open from 8 AM to 10 PM Monday through Saturday, and from 9 AM to 5 PM on Sunday. | 0.72 | ✅ |
| Factual | What are the hostel curfew timings? | 9:30 PM | Hostel residents must return to the hostel by 9:30 PM. | 0.82 | ✅ |
| Paraphrased | Until when can I submit my undergrad application? | June 30 | The last date for undergraduate applications is June 30 every year. | 0.56 | ✅ |
| Paraphrased | Do I have to pay the whole fee at once? | No - two installments | No, you don’t have to pay the entire fee at once. According to the dataset, fees can be paid in two installments: the first at admission and the second before the start of the second semester. | 0.62 | ✅ |
| Paraphrased | What time must I be back in the dorm at night? | 9:30 PM | You need to be back in the dorm by 9:30 PM. | 0.50 | ✅ |
| Paraphrased | Can I get a tuition discount for scoring high in board exams? | 25% waiver for >90% in Class 12 | Yes. Students who score above 90 % in Class 12 receive a merit scholarship that gives a 25 % tuition waiver. | 0.49 | ✅ |
| Out-of-dataset | Who is the prime minister of India? | REFUSAL | I could not find this information in the provided dataset. 😊 I can only answer from the data I've been given (for example: Admissions, Fees, Scholarships, Academics, Hostel, Library, Placements, Campus). Feel free to ask me about any of those, or try rephrasing your question! | 0.12 | ✅ |
| Out-of-dataset | Does the college offer a PhD in Physics? | REFUSAL | I could not find this information in the provided dataset. | 0.43 | ✅ |
| Out-of-dataset | What is the capital of France? | REFUSAL | I could not find this information in the provided dataset. 😊 I can only answer from the data I've been given (for example: Admissions, Fees, Scholarships, Academics, Hostel, Library, Placements, Campus). Feel free to ask me about any of those, or try rephrasing your question! | 0.14 | ✅ |