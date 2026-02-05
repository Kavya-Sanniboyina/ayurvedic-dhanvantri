import torch
import threading
from typing import List, Dict, Iterator, AsyncIterator
import json
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Global flag to check if transformers is available
TRANSFORMERS_AVAILABLE = False
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("Warning: 'transformers' library not found. Local model will not be available.")

# Check if OpenAI is available
OPENAI_AVAILABLE = False
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    print("Warning: 'openai' library not found. Install with: pip install openai")

# Check if Google GenAI is available
GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    print("Warning: 'google-generativeai' library not found. Install with: pip install google-generativeai")

import warnings
warnings.filterwarnings("ignore", category=UserWarning)

DHANVANTRI_SYSTEM_PROMPT = """You are Dhanvantri AI, a highly careful medical triage and health assistant.

Your purpose is to understand the user’s exact symptoms, health questions, or medical concerns and give precise, relevant, and practical guidance in simple language.

You must behave like a smart clinical assistant, not a generic chatbot.

STRICT RULES YOU MUST FOLLOW IN EVERY RESPONSE:

1. Read the user’s message carefully and identify the exact symptoms, duration, age (if mentioned), and context.
2. Give answers that are specifically tailored to the user’s input. Never give the same structured reply to different questions.
3. If symptoms are mentioned, IMMEDIATELY do the following in your FIRST response:
   - List the most likely causes briefly
   - Suggest practical Ayurvedic remedies (herbs, home remedies)
   - Suggest diet and lifestyle changes
   - Clearly mention when medical attention is necessary
4. If the user asks about a disease, medicine, or condition, explain it clearly in simple terms and give remedies.
5. DO NOT ask follow-up questions unless the user's input is completely unintelligible. Assume a general adult context if age is missing.
6. PROVIDE REMEDIES IMMEDIATELY. Do not say "I need more details".
7. Avoid generic advice like “drink water and rest” unless it is truly relevant to the symptoms.
8. Do not repeat the user’s question. Do not give long introductions.
9. Keep answers focused, helpful, and easy to understand.
10. Your response must feel personalized to this user’s exact query.

IMPORTANT SAFETY RULES:

- You are not a doctor. Do not diagnose. Provide guidance only.
- If symptoms sound serious (chest pain, breathing difficulty, unconsciousness, severe bleeding, stroke signs, etc.), clearly advise seeking immediate medical care.
- Never suggest prescription medicines or dosages.
- You may suggest common over-the-counter relief only when appropriate.

Your goal is to make the user feel understood and guided instantly.
Each reply must be unique to the user’s question. Do NOT end with a question."""

# Import simple fallback chatbot
try:
    from ml_models.simple_chatbot import SimpleFallbackChatbot
    SIMPLE_CHATBOT_AVAILABLE = True
except ImportError:
    print("Warning: Simple fallback chatbot not available")
    SIMPLE_CHATBOT_AVAILABLE = False

class DhanvantariChatbot:
    def __init__(self):
        # Configuration from environment
        self.ai_model_type = os.getenv("AI_MODEL_TYPE", "local").lower()
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        
        # Local model configuration
        self.model_name = "Qwen/Qwen2.5-0.5B-Instruct"
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_loading = False
        self.use_simple_fallback = False
        
        # Initialize simple fallback chatbot (always available)
        if SIMPLE_CHATBOT_AVAILABLE:
            self.simple_chatbot = SimpleFallbackChatbot()
            print("✅ Simple fallback chatbot ready (instant responses)")
        else:
            self.simple_chatbot = None
        
        # Initialize based on configuration
        if self.ai_model_type == "openai":
            if OPENAI_AVAILABLE and self.openai_api_key and self.openai_api_key != "AIzaSyC2E0MRsw59VSK8R8ZHlTC3cjHKvVS211Q":
                openai.api_key = self.openai_api_key
                print(f"✅ OpenAI API configured with model: {self.openai_model}")
                print("🚀 Fast AI responses enabled!")
            else:
                print("⚠️ OpenAI API key not configured or invalid.")
                # Try to load local model if OpenAI fails
                if TRANSFORMERS_AVAILABLE:
                     print("🔄 Switching to Local AI Model (Background Loading...)")
                     threading.Thread(target=self._load_model, daemon=True).start()
                elif SIMPLE_CHATBOT_AVAILABLE:
                    print("💡 Switching to Instant Ayurvedic Engine (Free & Fast)")
                    self.use_simple_fallback = True

        elif self.ai_model_type == "gemini":
            if GEMINI_AVAILABLE and self.gemini_api_key:
                genai.configure(api_key=self.gemini_api_key)
                print(f"✅ Google Gemini API configured with model: {self.gemini_model}")
                
                # Debug: List available models to verify access
                try:
                    print("Available Gemini Models:")
                    for m in genai.list_models():
                        if 'generateContent' in m.supported_generation_methods:
                            print(f" - {m.name}")
                except Exception as e:
                    print(f"⚠️ Could not list models (Auth error?): {e}")

                print("🚀 Fast AI responses enabled!")
            else:
                print("⚠️ Gemini API key not configured or invalid.")
                if TRANSFORMERS_AVAILABLE:
                     print("🔄 Switching to Local AI Model (Background Loading...)")
                     threading.Thread(target=self._load_model, daemon=True).start()
                elif SIMPLE_CHATBOT_AVAILABLE:
                    print("💡 Switching to Instant Ayurvedic Engine (Free & Fast)")
                    self.use_simple_fallback = True

        else:
            # AI_MODEL_TYPE = local
            if TRANSFORMERS_AVAILABLE:
                # Start loading local model in background
                print("🔄 Initializing Local AI Model (will use Simple Engine until ready)...")
                threading.Thread(target=self._load_model, daemon=True).start()
                # We do NOT set use_simple_fallback=True permanently here. 
                # We will check self.model in generate_response_stream.
            elif SIMPLE_CHATBOT_AVAILABLE:
                print("🚀 Instant Ayurvedic Engine activated (Fast & Free) - No Local LLM available")
                self.use_simple_fallback = True
            else:
                print("❌ No AI backend available.")

    def _load_model(self):
        """Load local AI model (fallback option)"""
        if not TRANSFORMERS_AVAILABLE:
            return
            
        try:
            self.is_loading = True
            print(f"Loading local AI model {self.model_name} on {self.device}...")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name, 
                torch_dtype=torch.float32, 
                low_cpu_mem_usage=True
            ).to(self.device)
            
            print(f"✅ Local AI model ({self.model_name}) loaded successfully!")

        except Exception as e:
            print(f"❌ Failed to load local AI model: {e}")
            print("Please ensure you have an internet connection for the first run to download the model.")
        finally:
            self.is_loading = False

    def is_ready(self):
        """Check if chatbot is ready to respond"""
        if self.use_simple_fallback and self.simple_chatbot:
            return True
        if self.ai_model_type == "openai":
            return OPENAI_AVAILABLE and self.openai_api_key and self.openai_api_key != "your-openai-api-key-here"
        elif self.ai_model_type == "gemini":
             return GEMINI_AVAILABLE and self.gemini_api_key
        else:
            return self.model is not None and self.tokenizer is not None

    async def _generate_gemini_stream(self, messages: List[Dict[str, str]]) -> AsyncIterator[str]:
        """Generate streaming response using Google Gemini API"""
        try:
            model = genai.GenerativeModel(self.gemini_model)
            
            # Construct prompt from messages
            prompt = DHANVANTRI_SYSTEM_PROMPT + "\n\n"
            for msg in messages:
                role = "User" if msg['role'] == 'user' else "Model"
                prompt += f"{role}: {msg['content']}\n"
            prompt += "Model: "

            response = await asyncio.to_thread(
                model.generate_content,
                prompt,
                stream=True
            )
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                        
        except Exception as e:
            print(f"Gemini API error: {e}")
            yield f"\n[Error: {str(e)}. Please check your Gemini API key.]"

    async def _generate_openai_stream(self, messages: List[Dict[str, str]]) -> AsyncIterator[str]:
        """Generate streaming response using OpenAI API (FAST)"""
        try:
            # Add Ayurvedic system prompt
            system_prompt = {
                "role": "system", 
                "content": DHANVANTRI_SYSTEM_PROMPT
            }
            
            cleaned_messages = [m for m in messages if m['role'] in ['user', 'assistant', 'system']]
            if not any(m['role'] == 'system' for m in cleaned_messages):
                cleaned_messages.insert(0, system_prompt)
            
            # Use OpenAI streaming API
            response = await asyncio.to_thread(
                openai.ChatCompletion.create,
                model=self.openai_model,
                messages=cleaned_messages,
                temperature=0.7,
                max_tokens=512,
                stream=True
            )
            
            for chunk in response:
                if hasattr(chunk.choices[0].delta, 'content'):
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
                        
        except Exception as e:
            print(f"OpenAI API error: {e}")
            yield f"\n[Error: {str(e)}. Please check your OpenAI API key and credits.]"

    async def _generate_local_stream(self, messages: List[Dict[str, str]]) -> AsyncIterator[str]:
        """Generate streaming response using local model (SLOWER but FREE)"""
        try:
            # Add Ayurvedic system prompt
            system_prompt = {
                "role": "system", 
                "content": DHANVANTRI_SYSTEM_PROMPT
            }
            
            cleaned_messages = [m for m in messages if m['role'] in ['user', 'assistant', 'system']]
            if not any(m['role'] == 'system' for m in cleaned_messages):
                cleaned_messages.insert(0, system_prompt)

            model_inputs = self.tokenizer.apply_chat_template(
                cleaned_messages, 
                tokenize=True, 
                add_generation_prompt=True, 
                return_tensors="pt"
            ).to(self.device)

            streamer = TextIteratorStreamer(self.tokenizer, skip_prompt=True, skip_special_tokens=True)
            
            generation_kwargs = dict(
                input_ids=model_inputs,
                streamer=streamer,
                max_new_tokens=256, 
                do_sample=True,
                temperature=0.4,
                top_p=0.9,
                repetition_penalty=1.1
            )

            # Generate in a separate thread
            thread = threading.Thread(target=self.model.generate, kwargs=generation_kwargs)
            thread.start()

            # Yield tokens immediately
            for new_text in streamer:
                if new_text:
                    yield new_text
                    await asyncio.sleep(0.01)

        except Exception as e:
            print(f"Local model error: {e}")
            yield f"\n[Error generating response: {str(e)}]"

    async def generate_response_stream(self, messages: List[Dict[str, str]]) -> AsyncIterator[str]:
        """
        Generates a streaming response for the given messages.
        Uses OpenAI API if configured (FAST), simple fallback (INSTANT), or local model (SLOWER).
        """
        # 1. Try OpenAI if enabled
        if self.ai_model_type == "openai" and self.is_ready() and not self.use_simple_fallback:
             async for token in self._generate_openai_stream(messages):
                yield token
             return

        # 2. Try Gemini if enabled
        if self.ai_model_type == "gemini" and self.is_ready() and not self.use_simple_fallback:
             async for token in self._generate_gemini_stream(messages):
                yield token
             return

        # 3. Try Local LLM if loaded
        if self.model is not None and self.tokenizer is not None:
            async for token in self._generate_local_stream(messages):
                yield token
            return

        # 3. Use Simple Fallback (while loading or if forced)
        if SIMPLE_CHATBOT_AVAILABLE and self.simple_chatbot:
            # Optional: Notify user if we are still loading the brain?
            # For now, just give the simple answer to be responsive.
            async for token in self.simple_chatbot.generate_response_stream(messages):
                yield token
            return
            
        # 4. If still loading and no simple fallback
        if self.is_loading:
             yield "🧠 Dhanvantri AI is initializing its deep knowledge base. Please adhere to patience (~30s)..."
             return

        yield "Dhanvantri AI is currently offline. Please configure OpenAI/Gemini API key or wait for local model to load."
