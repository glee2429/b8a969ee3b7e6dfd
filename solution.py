import asyncio
import websockets
import json
import re
import urllib.request

async def run():
    uri = "wss://neonhealth.software/agent-puzzle/challenge"
    print("Connecting to NEON...")
    
    async with websockets.connect(uri) as ws:
        print("Connected! Waiting for challenges...\n")
        
        while True:
            try:
                msg = await ws.recv()
                data = json.loads(msg)
                
                if data["type"] == "challenge":
                    # Decode scrambled message by sorting on timestamp
                    sorted_words = sorted(data["message"], key=lambda x: x["timestamp"])
                    decoded = " ".join(w["word"] for w in sorted_words)
                    print(f"--- DECODED MESSAGE ---")
                    print(decoded)
                    print(f"-----------------------")
                    
                    # Auto-respond to math/harmonic sequence challenges
                    if "transmit the result" in decoded and "pound key" in decoded:
                        # Extract math expression
                        math_match = re.search(r":\s*(.+?)$", decoded)
                        if math_match:
                            expr = math_match.group(1).strip()
                            # Convert Math.floor to Python
                            expr = expr.replace("Math.floor", "int")
                            result = str(eval(expr))
                            response = json.dumps({"type": "enter_digits", "digits": result + "#"})
                            print(f"Math expression: {expr} = {result}")
                            print(f"Auto-responding: {response}")
                            await ws.send(response)
                            continue

                    # Auto-respond to Wikipedia API lookup
                    if "wikipedia" in decoded.lower() and "/page/summary/" in decoded:
                        title_match = re.search(r"['\u2018\u2019]([^'\u2018\u2019]+)['\u2018\u2019]", decoded)
                        word_match = re.search(r"(\d+)(?:st|nd|rd|th)\s+word", decoded)
                        if title_match and word_match:
                            title = title_match.group(1)
                            nth = int(word_match.group(1))
                            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
                            print(f"Fetching: {url}")
                            req = urllib.request.Request(url, headers={"User-Agent": "NeonChallenge/1.0"})
                            resp = urllib.request.urlopen(req)
                            wiki_data = json.loads(resp.read().decode())
                            summary = wiki_data.get("extract", "")
                            print(f"Summary: {summary}")
                            words = summary.split()
                            answer = words[nth - 1] if nth <= len(words) else ""
                            print(f"Word #{nth}: {answer}")
                            response = json.dumps({"type": "speak_text", "text": answer})
                            print(f"Auto-responding: {response}")
                            await ws.send(response)
                            continue
                    
                    # Track sent responses for verification challenges
                    if not hasattr(run, 'sent_responses'):
                        run.sent_responses = {}

                    # Auto-respond to verification/recall challenges
                    if "earlier you transmitted" in decoded.lower() or "speak the" in decoded.lower() and "word of that transmission" in decoded.lower():
                        # Find which topic they're asking about
                        topic_match = re.search(r"transmitted your crew member's (.+?)\.", decoded)
                        word_match = re.search(r"(\d+)(?:st|nd|rd|th)\s+word", decoded)
                        if topic_match and word_match:
                            topic = topic_match.group(1).strip().lower()
                            nth = int(word_match.group(1))
                            prev_text = run.sent_responses.get(topic, "")
                            words = prev_text.split()
                            answer = words[nth - 1] if nth <= len(words) else ""
                            print(f"Recall: topic='{topic}', word #{nth} of '{prev_text}' = '{answer}'")
                            response = json.dumps({"type": "speak_text", "text": answer})
                            print(f"Auto-responding: {response}")
                            await ws.send(response)
                            continue

                    # Auto-respond to crew member resume questions
                    resume_responses = {
                        "skills": "AI Engineer skilled in Python, Golang, AWS, Kafka, ElasticSearch, LLM optimization, vector databases, and cloud infrastructure with DevOps expertise",
                        "work experience": "Built AI summarization services, vector search systems, and data pipelines at Slickdeals. Led data migrations and event-driven systems at Kiva Microfunds",
                        "education": "MS in Computer Science and AI from Oregon State University with 4.0 GPA. BS in Applied Mathematics and Statistics from Columbia University",
                        "best project": "Published first-author research paper at SIGMOD 2020 on AI-driven database optimization and relational learning over dirty data at Oregon State",
                        "reason": "Claire bridges AI and infrastructure with rare depth, from LLM optimization to Kafka pipelines, and has published ML research plus healthcare AI experience at Novartis",
                    }
                    
                    if "crew member" in decoded.lower() and "resume" in decoded.lower():
                        # Determine which type of summary is being asked for
                        decoded_lower = decoded.lower()
                        matched_key = None
                        if "skills" in decoded_lower:
                            matched_key = "skills"
                        elif "work experience" in decoded_lower:
                            matched_key = "work experience"
                        elif "education" in decoded_lower:
                            matched_key = "education"
                        elif "best project" in decoded_lower:
                            matched_key = "best project"
                        elif "reason" in decoded_lower or "granted access" in decoded_lower or "convince" in decoded_lower:
                            matched_key = "reason"
                        
                        if matched_key:
                            summary = resume_responses[matched_key]
                        else:
                            summary = resume_responses["skills"]
                        
                        # Store for later verification
                        run.sent_responses[matched_key or "skills"] = summary
                        
                        print(f"Resume topic: {matched_key}")
                        response = json.dumps({"type": "speak_text", "text": summary})
                        print(f"Auto-responding: {response}")
                        await ws.send(response)
                        continue
                    
                    # Auto-respond to vessel authorization code
                    if "vessel authorization code" in decoded.lower():
                        code = "b8a969ee3b7e6dfd#"
                        response = json.dumps({"type": "enter_digits", "digits": code})
                        print(f"Auto-responding: {response}")
                        await ws.send(response)
                        continue
                    
                    # Auto-respond to frequency selection checkpoint
                    if "respond on frequency" in decoded:
                        import re
                        # Get the first frequency mentioned (for AI co-pilot)
                        frequencies = re.findall(r"frequency\s+(\d+)", decoded)
                        if frequencies:
                            digit = frequencies[0]
                            response = json.dumps({"type": "enter_digits", "digits": digit})
                            print(f"Auto-responding: {response}")
                            await ws.send(response)
                            continue
                    
                    # Manual response for other challenge types
                    print("\nResponse type: (d) enter_digits  (s) speak_text")
                    choice = input("> ").strip().lower()
                    
                    if choice == "d":
                        digits = input("Enter digits: ").strip()
                        response = json.dumps({"type": "enter_digits", "digits": digits})
                    elif choice == "s":
                        text = input("Enter text: ").strip()
                        response = json.dumps({"type": "speak_text", "text": text})
                    else:
                        # Allow pasting raw JSON directly
                        response = choice
                    
                    print(f"Sending: {response}")
                    await ws.send(response)
                    
                elif data["type"] == "error":
                    print(f"ERROR: {data['message']}")
                    
                else:
                    print(f"NEON: {json.dumps(data, indent=2)}")
                    
            except websockets.ConnectionClosed as e:
                print(f"\nDisconnected (code: {e.code}, reason: {e.reason})")
                break
            except Exception as e:
                print(f"\nError: {e}")
                break

if __name__ == "__main__":
    asyncio.run(run())