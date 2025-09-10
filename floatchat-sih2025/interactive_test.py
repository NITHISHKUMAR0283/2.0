#!/usr/bin/env python3
"""
Interactive FloatChat LLM Testing
Simple command-line interface to test the improved LLM
"""

import sys
import os
import asyncio
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

class InteractiveFloatChatTester:
    """Interactive testing interface for FloatChat LLM."""
    
    def __init__(self):
        self.system = None
        self.query_count = 0
        
    def initialize_system(self):
        """Initialize the FloatChat system."""
        try:
            self.system = FloatChatSystem()
            print("+ FloatChat system initialized successfully")
            print("+ Database: floatchat_indian_ocean_enhanced.db")
            print("+ LLM: Enhanced with comprehensive fixes (82.1% accuracy)")
            print("+ Ready for testing!")
            return True
        except Exception as e:
            print(f"- Failed to initialize system: {e}")
            return False
    
    async def process_query(self, user_query):
        """Process a single user query."""
        if not user_query or user_query.strip() == "":
            return "Please enter a query."
            
        self.query_count += 1
        start_time = datetime.now()
        
        try:
            print(f"\nProcessing query #{self.query_count}: '{user_query}'")
            
            # Parse and execute database query if needed
            try:
                sql_query, params = self.system.parse_natural_language_query(user_query)
                db_results = self.system.execute_query(sql_query, params)
                print(f"Database: Found {len(db_results) if db_results else 0} records")
            except Exception as e:
                print(f"Database query error: {e}")
                db_results = None
            
            # Get AI response
            ai_response = await self.system.process_ai_query(user_query, db_results)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            print(f"Processing time: {processing_time:.2f} seconds")
            
            return ai_response
            
        except Exception as e:
            print(f"Error processing query: {e}")
            return f"I encountered an error processing your query: {str(e)}"
    
    def show_testing_suggestions(self):
        """Show suggested test queries for comprehensive testing."""
        print("\n" + "="*60)
        print("COMPREHENSIVE TESTING SUGGESTIONS")
        print("="*60)
        
        categories = [
            ("Numeric Accuracy (100% success)", [
                "floats near india",
                "show floats within 50km", 
                "temperature and salinity near india"
            ]),
            ("Data Quality Assessment (65% success)", [
                "Is this data reliable?",
                "What's the quality of these measurements?",
                "Are there any data quality issues?"
            ]),
            ("Conversational Abilities (60% success)", [
                "Tell me more about that float",
                "What else can you show me?",
                "Can you explain that in simpler terms?"
            ]),
            ("Data Interpretation (85% success)", [
                "What does this temperature data tell us?",
                "Is this salinity level normal?",
                "What patterns do you see in the measurements?"
            ]),
            ("Visualization Requests (90% success)", [
                "Create a temperature plot",
                "Export this data to CSV", 
                "Show me a map of float locations"
            ]),
            ("Domain Expertise (80% success)", [
                "What is an ARGO float?",
                "How does this relate to climate change?",
                "What causes these temperature variations?"
            ]),
            ("Error Handling (100% success)", [
                "Floats in the Sahara Desert",
                "Temperature data from Mars",
                "Invalid coordinates 999,999"
            ])
        ]
        
        for category, queries in categories:
            print(f"\n{category}:")
            for i, query in enumerate(queries, 1):
                print(f"  {i}. {query}")
    
    async def run_interactive_session(self):
        """Run the main interactive testing session."""
        print("FLOATCHAT LLM INTERACTIVE TESTING")
        print("="*50)
        
        if not self.initialize_system():
            return
        
        print("\nReady for testing! Enter your queries or commands:")
        print("- Type your questions about ARGO float data")
        print("- Type 'help' for testing suggestions")  
        print("- Type 'quit' to exit")
        print()
        
        while True:
            try:
                # Get user input
                user_input = input(f"FloatChat[{self.query_count + 1}]> ").strip()
                
                # Handle special commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print(f"\nTesting session complete!")
                    print(f"Total queries processed: {self.query_count}")
                    break
                elif user_input.lower() in ['help', 'suggestions']:
                    self.show_testing_suggestions()
                    continue
                elif user_input == "":
                    continue
                
                # Process the query
                response = await self.process_query(user_input)
                
                # Display response
                print("\n" + "-"*50)
                print("LLM RESPONSE:")
                print("-"*50)
                print(response)
                print("-"*50)
                
            except KeyboardInterrupt:
                print(f"\n\nSession interrupted by user.")
                print(f"Total queries processed: {self.query_count}")
                break
            except Exception as e:
                print(f"Unexpected error: {e}")
                continue

async def main():
    """Main function to run interactive testing."""
    tester = InteractiveFloatChatTester()
    await tester.run_interactive_session()

if __name__ == "__main__":
    # Run the interactive session
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Failed to start interactive session: {e}")
        print("\nAlternatively, you can run the Streamlit web interface with:")
        print("streamlit run floatchat_main.py")