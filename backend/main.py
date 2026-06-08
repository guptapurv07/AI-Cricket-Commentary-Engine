import json
import asyncio
import os
from fastapi import FastAPI, HTTPException, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import T5Tokenizer, T5ForConditionalGeneration

# ==========================================
# 1. App Initialization & CORS Setup
# ==========================================
app = FastAPI(title="Cricket Commentary Generative Engine")

# Enable CORS so your React frontend can talk to the backend without blocking
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (localhost:5173, etc.)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 2. AI Model Loading
# ==========================================
MODEL_PATH = "./saved_model"

print("🧠 Loading fine-tuned cricket model into local memory...")
try:
    tokenizer = T5Tokenizer.from_pretrained(MODEL_PATH, legacy=False)
    model = T5ForConditionalGeneration.from_pretrained(MODEL_PATH)
    print("✅ Model loaded successfully! Ready for live commentary generation.")
except Exception as e:
    print(f"❌ Error loading model from {MODEL_PATH}: {e}")
    raise RuntimeError("Failed to load model files. Verify they are placed in './saved_model'")

# ==========================================
# 3. Request Schemas
# ==========================================
class DeliveryData(BaseModel):
    style: str
    over: str
    bowler: str
    batter: str
    event: str
    pressure: str

# ==========================================
# 4. API Endpoints
# ==========================================

@app.get("/health")
async def health_check():
    """Simple check to ensure the server is running."""
    return {"status": "online", "model": "T5-Cricket-v2"}


@app.post("/generate-commentary")
async def generate_commentary(data: DeliveryData):
    """The endpoint for the manual Single-Ball Generation Form."""
    try:
        # Reconstruct the exact prompt structure your model was fine-tuned on
        prompt = f"Style: {data.style} | Over: {data.over} | {data.bowler} to {data.batter} | Event: {data.event} | Pressure: {data.pressure}"
        
        # Tokenize the prompt
        input_ids = tokenizer(prompt, return_tensors="pt").input_ids
        
        # Run inference using the optimal parameters
        outputs = model.generate(
            input_ids, 
            max_length=64, 
            num_beams=4, 
            early_stopping=True
        )
        
        # Decode tokens back into a natural sentence
        commentary = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return {
            "success": True,
            "prompt_used": prompt,
            "commentary": commentary
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.post("/stream_match")
async def stream_match(file: UploadFile = File(...), persona: str = Form(...)):
    print("--- 🚨 REACHED THE ENDPOINT! ---")
    print(f"\n📥 Received file: {file.filename}")
    content = await file.read()
    
    try:
        match_data = json.loads(content)
        print("✅ JSON parsed successfully")
    except Exception as e:
        print(f"❌ JSON Parse Error: {e}")
        return {"error": "Invalid JSON"}

    async def event_generator():
        current_score = 0
        wickets_down = 0

        try:
            deliveries_to_process = []
            
            # 🕵️‍♂️ UNIVERSAL PARSER: Detect which JSON structure was uploaded
            if isinstance(match_data, list):
                print("📋 Detected Flat List JSON Format")
                for ball in match_data:
                    deliveries_to_process.append({
                        "over_ball": ball.get("over", "0.0"),
                        "batter": ball.get("batter", "Unknown"),
                        "bowler": ball.get("bowler", "Unknown"),
                        # Safely extract runs if event is "1 run", "6 runs", etc.
                        "runs": int(str(ball.get("event", "0")).split()[0]) if "run" in str(ball.get("event", "")).lower() else 0,
                        "is_wicket": "Wicket" in str(ball.get("event", "")),
                        "pressure": ball.get("pressure", "HIGH")
                    })
                    
            elif isinstance(match_data, dict):
                print("📂 Detected Nested Dictionary JSON Format")
                innings_list = match_data.get("innings", [])
                if innings_list:
                    overs = innings_list[0].get("overs", [])
                    for over_data in overs:
                        over_num = over_data.get("over", 0)
                        for ball_idx, d in enumerate(over_data.get("deliveries", [])):
                            runs = d.get("runs", {}).get("total", 0)
                            is_wicket = d.get("runs", {}).get("is_wicket", False)
                            deliveries_to_process.append({
                                "over_ball": f"{over_num}.{ball_idx + 1}",
                                "batter": d.get("batter", "Unknown"),
                                "bowler": d.get("bowler", "Unknown"),
                                "runs": runs,
                                "is_wicket": is_wicket,
                                "pressure": "HIGH"
                            })

            print(f"🏏 Found {len(deliveries_to_process)} deliveries to process.")

            if not deliveries_to_process:
                yield f"data: {json.dumps({'error': 'No deliveries found in file'})}\n\n"
                return

            for ball in deliveries_to_process:
                # Update running totals
                current_score += ball["runs"]
                if ball["is_wicket"]:
                    wickets_down += 1
                    
                event_str = "Wicket" if ball["is_wicket"] else f"{ball['runs']} runs"
                print(f"🎙️ Generating AI line: {ball['bowler']} to {ball['batter']} ({event_str})")
                
                # 🧠 Run the AI Brain
                prompt = f"Style: {persona} | Over: {ball['over_ball']} | {ball['bowler']} to {ball['batter']} | Event: {event_str} | Pressure: {ball['pressure']}"
                input_ids = tokenizer(prompt, return_tensors="pt").input_ids
                outputs = model.generate(input_ids, max_length=64, num_beams=4, early_stopping=True)
                commentary_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
                
                # 📦 Package exactly how React expects it
                payload = {
                    "current_score": current_score,
                    "wickets_down": wickets_down,
                    "over_ball": ball['over_ball'],
                    "batter": ball['batter'],
                    "bowler": ball['bowler'],
                    "is_wicket": ball['is_wicket'],
                    "runs": ball['runs'],
                    "commentary": commentary_text
                }
                
                print(f"📤 Sending to UI: Score {current_score}/{wickets_down} | {commentary_text[:35]}...")
                yield f"data: {json.dumps(payload)}\n\n"
                
                # Pause for 2.5 seconds to simulate a live match
                await asyncio.sleep(2.5) 
                
            print("🏁 Stream complete!")
                
        except Exception as e:
            import traceback
            print(f"❌ Error processing stream: {e}")
            traceback.print_exc() # Prints the exact line of the crash
            yield f"data: {json.dumps({'error': f'Stream failed: {str(e)}'})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

