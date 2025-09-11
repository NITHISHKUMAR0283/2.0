#!/usr/bin/env python3
"""
FloatChat Complete CLI Interface
Production-ready command line interface for ARGO float data analysis
Integrates all components: databases, RAG system, LLM, and visualization
"""

import os
import sys
import argparse
from pathlib import Path
import json
from datetime import datetime
from final_rag_llm_system import ProductionRAGSystem
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FloatChatCLI:
    """Complete FloatChat command line interface"""
    
    def __init__(self):
        self.groq_api_key = os.getenv('GROQ_API_KEY', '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')
        self.rag_system = None
        self.session_file = 'floatchat_session.json'
        self.session_data = self._load_session()
        
    def _load_session(self):
        """Load session data"""
        if os.path.exists(self.session_file):
            with open(self.session_file, 'r') as f:
                return json.load(f)
        return {'queries': [], 'stats': {'total_queries': 0, 'last_session': None}}
    
    def _save_session(self):
        """Save session data"""
        with open(self.session_file, 'w') as f:
            json.dump(self.session_data, f, indent=2)
    
    def initialize_system(self):
        """Initialize the RAG system"""
        print("🌊 FloatChat: AI-Powered ARGO Ocean Data Discovery")
        print("=" * 60)
        print("Initializing comprehensive oceanographic analysis system...")
        
        try:
            self.rag_system = ProductionRAGSystem(self.groq_api_key)
            self.rag_system.load_database()
            print("✅ System initialized successfully!")
            print(f"📊 Vector database ready with comprehensive ARGO float data")
            return True
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            return False
    
    def interactive_mode(self):
        """Interactive query mode"""
        print("\n🔍 Interactive Query Mode")
        print("Type your questions about ARGO floats and oceanographic data.")
        print("Type 'help' for examples, 'stats' for statistics, 'quit' to exit.\n")
        
        while True:
            try:
                query = input("FloatChat> ").strip()
                
                if not query:
                    continue
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye! Thank you for using FloatChat.")
                    break
                
                elif query.lower() == 'help':
                    self._show_help()
                    continue
                
                elif query.lower() == 'stats':
                    self._show_stats()
                    continue
                
                elif query.lower() == 'examples':
                    self._show_examples()
                    continue
                
                elif query.lower().startswith('save'):
                    self._save_query_results(query)
                    continue
                
                # Process the query
                self._process_query(query)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye! Thank you for using FloatChat.")
                break
            except Exception as e:
                print(f"❌ Error processing query: {e}")
    
    def _process_query(self, query: str):
        """Process a single query"""
        print(f"\n🔍 Analyzing: {query}")
        print("-" * 60)
        
        start_time = datetime.now()
        
        try:
            # Get analysis from RAG system
            analysis = self.rag_system.comprehensive_analysis(query)
            
            # Display results
            self._display_results(analysis)
            
            # Update session
            processing_time = (datetime.now() - start_time).total_seconds()
            self._update_session(query, analysis, processing_time)
            
        except Exception as e:
            print(f"❌ Query processing failed: {e}")
    
    def _display_results(self, analysis: dict):
        """Display analysis results in a formatted way"""
        # Data summary
        print(f"📊 DATA SUMMARY:")
        summary = analysis['data_summary']
        print(f"   • Total Sources: {summary['total_sources']}")
        print(f"   • Active Floats: {summary['active_floats']}")
        print(f"   • Historical Data: {summary['historical_data']}")
        print(f"   • Depth Layers: {summary['depth_layers']}")
        print(f"   • Knowledge Base: {summary['knowledge_base']}")
        
        # Main response
        print(f"\n🤖 ANALYSIS:")
        print(analysis['response'])
        
        # Top sources
        print(f"\n📋 TOP SOURCES:")
        for i, source in enumerate(analysis['top_sources'][:3], 1):
            print(f"   {i}. {source['type']} from {source['database']} (Relevance: {source['relevance']:.3f})")
            print(f"      {source['description'][:100]}...")
        
        # Suggestions
        print(f"\n💡 FOLLOW-UP SUGGESTIONS:")
        for i, suggestion in enumerate(analysis['suggestions'][:3], 1):
            print(f"   {i}. {suggestion}")
        
        print("\n" + "=" * 60)
    
    def _update_session(self, query: str, analysis: dict, processing_time: float):
        """Update session data"""
        self.session_data['queries'].append({
            'query': query,
            'timestamp': analysis['timestamp'],
            'processing_time': processing_time,
            'sources_found': analysis['data_summary']['total_sources']
        })
        
        self.session_data['stats']['total_queries'] += 1
        self.session_data['stats']['last_session'] = datetime.now().isoformat()
        
        # Keep only last 50 queries
        if len(self.session_data['queries']) > 50:
            self.session_data['queries'] = self.session_data['queries'][-50:]
        
        self._save_session()
    
    def _show_help(self):
        """Show help information"""
        print("""
🆘 FLOATCHAT HELP

📝 QUERY EXAMPLES:
   • "What active ARGO floats are in the Indian Ocean?"
   • "Show temperature data from the Arabian Sea"
   • "Compare salinity between active and dead floats"
   • "What is the mixed layer depth in Bay of Bengal?"
   • "How many floats are operational?"
   • "Explain thermocline structure in Indian Ocean"

🔍 QUERY TYPES:
   • Regional queries (Arabian Sea, Bay of Bengal, etc.)
   • Parameter queries (temperature, salinity, depth)
   • Comparative analysis (active vs historical)
   • Statistical analysis (averages, ranges, trends)
   • Educational queries (explanations, definitions)

⌨️ COMMANDS:
   • help - Show this help
   • examples - Show detailed examples
   • stats - Show session statistics
   • save [filename] - Save last query results
   • quit/exit - Exit FloatChat

📊 DATA COVERAGE:
   • 8 Active ARGO floats with real-time data
   • 17 Historical floats with comprehensive records
   • Depth coverage: 0-2000 meters
   • Regions: Arabian Sea, Bay of Bengal, Central/Southern Indian Ocean
        """)
    
    def _show_examples(self):
        """Show detailed query examples"""
        examples = [
            {
                "category": "Active Float Monitoring",
                "queries": [
                    "List all active ARGO floats currently operational",
                    "Show battery status of active floats",
                    "Which floats transmitted data in the last 24 hours?"
                ]
            },
            {
                "category": "Regional Oceanography",
                "queries": [
                    "Compare temperature between Arabian Sea and Bay of Bengal",
                    "What are the salinity characteristics of Central Indian Ocean?",
                    "Show vertical structure in different ocean regions"
                ]
            },
            {
                "category": "Parameter Analysis",
                "queries": [
                    "What is the temperature range at 500m depth?",
                    "Show mixed layer depth variations across regions",
                    "Analyze salinity gradients in the thermocline"
                ]
            },
            {
                "category": "Comparative Studies",
                "queries": [
                    "Compare data quality between active and historical floats",
                    "How do recent measurements compare to historical averages?",
                    "Show differences in coverage between float types"
                ]
            },
            {
                "category": "Educational Queries",
                "queries": [
                    "Explain how ARGO floats measure ocean parameters",
                    "What is the significance of mixed layer depth?",
                    "How do seasonal patterns affect ocean structure?"
                ]
            }
        ]
        
        print("\n📚 DETAILED QUERY EXAMPLES:\n")
        for example in examples:
            print(f"🔹 {example['category']}:")
            for query in example['queries']:
                print(f"   • \"{query}\"")
            print()
    
    def _show_stats(self):
        """Show session statistics"""
        stats = self.session_data['stats']
        queries = self.session_data['queries']
        
        print(f"\n📈 SESSION STATISTICS:")
        print(f"   • Total Queries: {stats['total_queries']}")
        print(f"   • Current Session Queries: {len(queries)}")
        
        if queries:
            avg_processing = sum(q.get('processing_time', 0) for q in queries) / len(queries)
            avg_sources = sum(q.get('sources_found', 0) for q in queries) / len(queries)
            
            print(f"   • Average Processing Time: {avg_processing:.2f}s")
            print(f"   • Average Sources Found: {avg_sources:.1f}")
            print(f"   • Last Query: {queries[-1]['query'][:50]}...")
        
        if stats['last_session']:
            print(f"   • Last Session: {stats['last_session'][:19]}")
    
    def _save_query_results(self, command: str):
        """Save query results to file"""
        if not self.session_data['queries']:
            print("❌ No queries to save")
            return
        
        parts = command.split()
        filename = parts[1] if len(parts) > 1 else f"floatchat_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(self.session_data, f, indent=2)
            print(f"✅ Results saved to {filename}")
        except Exception as e:
            print(f"❌ Failed to save results: {e}")
    
    def batch_mode(self, queries_file: str):
        """Batch processing mode"""
        print(f"📄 Batch Processing Mode: {queries_file}")
        
        try:
            with open(queries_file, 'r') as f:
                queries = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            print(f"Processing {len(queries)} queries...")
            
            results = []
            for i, query in enumerate(queries, 1):
                print(f"\n[{i}/{len(queries)}] Processing: {query}")
                try:
                    analysis = self.rag_system.comprehensive_analysis(query)
                    results.append({
                        'query': query,
                        'analysis': analysis,
                        'success': True
                    })
                    print(f"✅ Completed successfully")
                except Exception as e:
                    print(f"❌ Failed: {e}")
                    results.append({
                        'query': query,
                        'error': str(e),
                        'success': False
                    })
            
            # Save batch results
            output_file = f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            print(f"\n✅ Batch processing completed. Results saved to {output_file}")
            
        except FileNotFoundError:
            print(f"❌ Queries file not found: {queries_file}")
        except Exception as e:
            print(f"❌ Batch processing failed: {e}")
    
    def info_mode(self):
        """Show system information"""
        print("🌊 FloatChat System Information")
        print("=" * 60)
        
        # Database info
        print("📊 DATABASE STATUS:")
        dead_db = "floatchat_indian_ocean_enhanced.db"
        active_db = "floatchat_active_indian_ocean.db"
        
        if os.path.exists(dead_db):
            size = os.path.getsize(dead_db) / (1024*1024)  # MB
            print(f"   • Dead Floats DB: {dead_db} ({size:.1f} MB)")
        
        if os.path.exists(active_db):
            size = os.path.getsize(active_db) / (1024*1024)  # MB
            print(f"   • Active Floats DB: {active_db} ({size:.1f} MB)")
        
        # Vector database info
        vector_db = "production_vectors.faiss"
        metadata_db = "production_metadata.pkl"
        
        if os.path.exists(vector_db):
            size = os.path.getsize(vector_db) / (1024*1024)  # MB
            print(f"   • Vector DB: {vector_db} ({size:.1f} MB)")
        
        # System capabilities
        print("\n🚀 SYSTEM CAPABILITIES:")
        print("   • Real-time ARGO float monitoring")
        print("   • Historical oceanographic data analysis")
        print("   • Advanced semantic search with FAISS")
        print("   • LLM-powered natural language responses")
        print("   • Multi-regional Indian Ocean coverage")
        print("   • Depth-stratified oceanographic analysis")
        
        # Session info
        if self.session_data['stats']['total_queries'] > 0:
            print(f"\n📈 SESSION INFO:")
            print(f"   • Total Queries Processed: {self.session_data['stats']['total_queries']}")
            print(f"   • Session History: {len(self.session_data['queries'])} recent queries")
        
        print("\n🔗 DATA SOURCES:")
        print("   • ARGO Global Data Repository")
        print("   • Indian ARGO Project (INCOIS)")
        print("   • Real-time satellite transmissions")
        print("   • Quality-controlled oceanographic datasets")

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description="FloatChat: AI-Powered ARGO Ocean Data Discovery and Visualization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python floatchat_complete_cli.py                    # Interactive mode
  python floatchat_complete_cli.py --batch queries.txt # Batch processing
  python floatchat_complete_cli.py --info             # System information
  python floatchat_complete_cli.py --query "Show active floats"  # Single query
        """
    )
    
    parser.add_argument('--interactive', '-i', action='store_true', default=True,
                       help='Interactive query mode (default)')
    parser.add_argument('--batch', '-b', metavar='FILE',
                       help='Batch processing mode with queries file')
    parser.add_argument('--query', '-q', metavar='QUERY',
                       help='Process single query and exit')
    parser.add_argument('--info', action='store_true',
                       help='Show system information')
    
    args = parser.parse_args()
    
    # Initialize CLI
    cli = FloatChatCLI()
    
    # Show info mode
    if args.info:
        cli.info_mode()
        return
    
    # Initialize system for query processing
    if args.batch or args.query or args.interactive:
        if not cli.initialize_system():
            sys.exit(1)
    
    # Process based on mode
    if args.batch:
        cli.batch_mode(args.batch)
    elif args.query:
        cli._process_query(args.query)
    else:
        cli.interactive_mode()

if __name__ == "__main__":
    main()