import ollama
import time
from typing import List, Dict
import sys

class LLaMaPoC:
    def __init__(self):
        self.model_name = "llama3.2:latest"
        self.conversation_history: List[Dict[str, str]] = []
        
    def clear_screen(self):
        """Clear the console screen for better readability."""
        print("\033[H\033[J", end="")
        
    def print_welcome(self):
        """Display a welcome message and instructions."""
        print("=" * 60)
        print("Welcome to the LLaMA AI Assistant!")
        print("This is a proof of concept to help you explore your AI use case.")
        print("=" * 60)
        print("\nHow to use:")
        print("1. Describe your use case or ask questions")
        print("2. The AI will respond and simulate the experience")
        print("3. Type 'exit' to end the session")
        print("4. Type 'clear' to start a fresh conversation")
        print("\n" + "=" * 60 + "\n")

    def get_user_input(self) -> str:
        """Get input from the user with a friendly prompt."""
        return input("\n👤 Please describe your use case or ask a question:\n> ").strip()

    def format_ai_response(self, response: str) -> str:
        """Format the AI's response for better readability."""
        return f"\n🤖 AI Assistant:\n{response}\n"

    def handle_conversation(self, user_input: str) -> bool:
        """Handle the conversation flow and special commands."""
        if user_input.lower() == 'exit':
            print("\nThank you for using the LLaMA AI Assistant. Goodbye!")
            return False
        elif user_input.lower() == 'clear':
            self.conversation_history = []
            self.clear_screen()
            self.print_welcome()
            return True
        
        # Add user message to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        try:
            # Get AI response
            response = ollama.chat(
                model=self.model_name,
                messages=self.conversation_history
            )
            
            # Extract and format the response
            ai_response = response["message"]["content"]
            formatted_response = self.format_ai_response(ai_response)
            
            # Add AI response to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            print(formatted_response)
            
        except Exception as e:
            print(f"\n❌ Error: Something went wrong while getting the AI response: {str(e)}")
            print("Please try again or type 'exit' to quit.")
        
        return True

    def run(self):
        """Main loop to run the PoC application."""
        try:
            self.clear_screen()
            self.print_welcome()
            
            running = True
            while running:
                user_input = self.get_user_input()
                running = self.handle_conversation(user_input)
                
        except KeyboardInterrupt:
            print("\n\nExiting gracefully...")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {str(e)}")
            print("The application will now exit.")
        finally:
            print("\nThank you for using the LLaMA AI Assistant!")

def main():
    """Entry point for the application."""
    poc = LLaMaPoC()
    poc.run()

if __name__ == "__main__":
    main()

# import ollama

# def test_llama_model():
#     response = ollama.chat(
#         model="llama3.2:latest",
#         messages=[
#             {
#                 "role": "user",
#                 "content": "Tell me an interesting fact about elephants",
#             },
#         ],
#     )
#     print("Model Response:")
#     print(response["message"]["content"])

# if __name__ == "__main__":
#     test_llama_model()
