#!/usr/bin/env python3
"""
🧹 FloatChat Ultimate - Cleanup Script
Remove redundant files after creating the unified ultimate system
Smart India Hackathon 2025 - Final Production Solution
"""

import os
import shutil
from pathlib import Path
import json

def get_redundant_files():
    """Get list of files that are now redundant after creating ultimate system"""
    
    # Files that are now redundant (replaced by floatchat_ultimate.py)
    redundant_main_files = [
        "floatchat_complete.py",  # Basic version with poor accuracy
        "streamlit_demo.py",      # Demo version only
        "floatchat_rag_main.py",  # RAG version (features integrated)
        # Keep floatchat_main.py as backup/reference
        
        # Test files that were used for development
        "simple_llm_test.py",
        "working_llm_test.py", 
        "fixed_llm_test.py",
        "final_llm_test.py",
        "ultimate_llm_test.py",
        "my_llm_test.py",
        "quick_test.py",
        "interactive_test.py",
        "simple_rag_test.py",
        "simple_vector_test.py",
        
        # Debug files used during development
        "debug_rag.py",
        "debug_query.py",
        "debug_list_query.py",
        "debug_temperature_query.py",
        "debug_llm_input.py",
        "debug_profile_queries.py",
        "debug_ambiguous_query.py",
        "debug_profiles_per_float.py",
        
        # Accuracy test files (features integrated)
        "test_llm_accuracy.py",
        "test_fixed_llm_accuracy.py",
        "test_fixed_accuracy_simple.py", 
        "test_llm_accuracy_comprehensive.py",
        "ultimate_accuracy_test.py",
        "final_accuracy_test.py",
        "quick_accuracy_fix_test.py",
        "accuracy_summary_quick.py",
        "test_accuracy_improvements.py",
        
        # Analysis files used for development
        "analyze_json_verification.py",
        "analyze_verification_simple.py",
        "accuracy_improvement_analysis.py",
        "trace_llm_data_flow.py",
        
        # Specialized test files
        "test_enhanced_ranking_simple.py",
        "test_enhanced_rag.py",
        "test_vector_pipeline.py", 
        "test_query_routing.py",
        "test_geographic_fix.py",
        "test_india_query.py",
        "test_chennai_fix.py",
        "test_srilanka_fix.py",
        "test_dynamic_locations.py",
        "test_dynamic_complete.py",
        "test_temperature_fix.py",
        "test_temperature_queries.py",
        "test_multiple_counts.py",
        "test_all_fixes.py",
        "test_fix.py",
        
        # Validation files
        "validate_fixes.py",
        "verify_fixes.py",
        "show_comprehensive_results.py",
        
        # Complex testing frameworks (integrated into ultimate)
        "comprehensive_llm_tester.py",
        "comprehensive_llm_test_categories.py",
        "comprehensive_test_results_demo.py",
        "run_focused_comprehensive_test.py",
        "test_coverage_analysis.py",
        "complete_llm_accuracy_tester.py",
        
        # Old setup files (replaced by enhanced version)
        "setup_database.py",
        "quick_db_setup.py", 
        "simple_db_setup.py",
        "extended_db_setup.py",
        "simple_setup.py",
        "setup_complete_system.py",
        
        # Specialized systems now integrated
        "streamlit_with_groq.py",
        "streamlit_enhanced_viz.py",
        "simplified_rag_pipeline.py",
        
        # Backend test files
        "run_backend_test.py",
        "test_groq_integration.py",
        "test_groq_setup.py",
        "quick_groq_test.py",
        "setup_groq_api.py",
        
        # Utility files integrated into ultimate
        "simple_embeddings.py",
        "simple_vector_store.py", 
        "simple_entities.py",
        "visualization_tools.py",
        "performance_optimization.py",
        "fix_unicode.py",
        
        # ARGO data processing (keep enhanced version)
        "ingest_real_argo_data.py",
        "ingest_real_argo_data_fixed.py",
        "expand_indian_ocean_database.py",
        "migrate_to_optimal_schema.py",
        "test_argopy_structure.py",
        "verify_enhanced_db.py",  # Keep this one for verification
        
        # Advanced systems (functionality integrated)
        "advanced_embeddings.py",
        "advanced_query_system.py", 
        "advanced_rag_system.py",
        "bulletproof_llm_system.py",  # Keep as reference
        "complete_rag_system.py",     # Keep as reference
        "production_vector_store.py", # Keep as reference
        # "ultimate_floatchat_system.py" - Keep as reference
        
        # Test and run files
        "comprehensive_tests.py",
        "run_tests.py",
        "test_complete_rag.py",
        "test_ultimate_system.py",
    ]
    
    # Documentation files to clean up (keep essential ones)
    redundant_docs = [
        # Keep these important docs:
        # - README.md
        # - DEPLOYMENT_GUIDE.md
        # - MASTER_DEVELOPMENT_GUIDE.md
        # - requirements.txt
        # - Dockerfile
        
        # Remove development-specific docs
        "COMPREHENSIVE_FIXES_REPORT.md",
        "COMPREHENSIVE_TESTING_FRAMEWORK.md", 
        "FINAL_LLM_ACCURACY_REPORT.md",
        "llm_accuracy_report_final.md",
        "VERIFICATION_EXPLAINED.md",
        "README_GROQ_INTEGRATION.md",
        "COMPLETE_SOLUTION_README.md",  # Replaced by ULTIMATE_DEPLOYMENT_GUIDE.md
        
        # Development tracking docs
        "SESSION_CACHE_COMPREHENSIVE.md",
        "ITERATION_TRACKER_COMPREHENSIVE.md",
        "PROJECT_CACHE.md",
        "NEXT_SESSION_GUIDE.md",
        "CLAUDE_PROMPTS_LIBRARY_OPTIMIZED.md",
        
        # Analysis docs
        "ARGO_DATABASE_ANALYSIS.md",
        "OPTIMAL_ARGO_DATABASE_SCHEMA.md",
        "PERFORMANCE_OPTIMIZATION_FRAMEWORK.md",
        "RISK_ANALYSIS_COMPREHENSIVE.md",
        "REQUIREMENTS_ANALYSIS_DEEP.md",
        "PROJECT_TODO_MASTER.md",
        "PROJECT_IMPLEMENTATION_GUIDE.md",
    ]
    
    # JSON result files from testing
    json_files = [
        f for f in os.listdir('.') if f.startswith('llm_accuracy_') and f.endswith('.json')
    ]
    
    # Temporary and cache files
    temp_files = [
        "nul",
        ".pytest_cache",
        "__pycache__",
        "*.pyc",
        "*.pyo",
        "*.pyd",
        ".coverage",
        "htmlcov",
    ]
    
    return redundant_main_files + redundant_docs + json_files, temp_files

def create_archive_folder():
    """Create archive folder for keeping important reference files"""
    archive_folder = Path("_ARCHIVE_OLD_IMPLEMENTATIONS")
    archive_folder.mkdir(exist_ok=True)
    
    # Create subfolders
    (archive_folder / "reference_systems").mkdir(exist_ok=True)
    (archive_folder / "development_docs").mkdir(exist_ok=True)
    (archive_folder / "test_results").mkdir(exist_ok=True)
    (archive_folder / "debug_tools").mkdir(exist_ok=True)
    
    return archive_folder

def archive_important_files():
    """Archive important files before cleanup"""
    archive_folder = create_archive_folder()
    
    # Files to archive (keep as reference)
    important_files = {
        "reference_systems": [
            "ultimate_floatchat_system.py",
            "bulletproof_llm_system.py",
            "complete_rag_system.py",
            "production_vector_store.py",
            "floatchat_main.py",  # Keep the accurate version as reference
        ],
        "development_docs": [
            "FINAL_LLM_ACCURACY_REPORT.md",
            "COMPREHENSIVE_FIXES_REPORT.md",
            "MASTER_DEVELOPMENT_GUIDE.md",
        ],
        "test_results": [
            f for f in os.listdir('.') if f.startswith('llm_accuracy_') and f.endswith('.json')
        ],
        "debug_tools": [
            "verify_enhanced_db.py",
            "comprehensive_tests.py",
        ]
    }
    
    files_archived = 0
    for category, files in important_files.items():
        category_path = archive_folder / category
        for file_name in files:
            if os.path.exists(file_name):
                try:
                    shutil.move(file_name, category_path / file_name)
                    files_archived += 1
                    print(f"📦 Archived: {file_name}")
                except Exception as e:
                    print(f"❌ Failed to archive {file_name}: {e}")
    
    return files_archived

def cleanup_files(redundant_files, temp_files, dry_run=True):
    """Clean up redundant files"""
    cleaned_files = 0
    
    # Clean up main redundant files
    for file_name in redundant_files:
        if os.path.exists(file_name):
            try:
                if dry_run:
                    print(f"🗑️  Would delete: {file_name}")
                else:
                    os.remove(file_name)
                    print(f"✅ Deleted: {file_name}")
                cleaned_files += 1
            except Exception as e:
                print(f"❌ Failed to delete {file_name}: {e}")
    
    # Clean up temp files and folders
    for pattern in temp_files:
        if pattern.startswith('.') or pattern == 'nul':
            # Direct file/folder names
            if os.path.exists(pattern):
                try:
                    if dry_run:
                        print(f"🗑️  Would delete: {pattern}")
                    else:
                        if os.path.isdir(pattern):
                            shutil.rmtree(pattern)
                        else:
                            os.remove(pattern)
                        print(f"✅ Deleted: {pattern}")
                    cleaned_files += 1
                except Exception as e:
                    print(f"❌ Failed to delete {pattern}: {e}")
    
    return cleaned_files

def cleanup_project_analysis_folder():
    """Clean up or archive PROJECT_ANALYSIS folder"""
    project_analysis = Path("PROJECT_ANALYSIS")
    if project_analysis.exists():
        archive_folder = Path("_ARCHIVE_OLD_IMPLEMENTATIONS")
        try:
            shutil.move(str(project_analysis), str(archive_folder / "PROJECT_ANALYSIS"))
            print("📦 Archived: PROJECT_ANALYSIS folder")
            return True
        except Exception as e:
            print(f"❌ Failed to archive PROJECT_ANALYSIS: {e}")
            return False
    return False

def create_cleanup_summary():
    """Create summary of what remains after cleanup"""
    essential_files = [
        "floatchat_ultimate.py",           # Main ultimate system
        "RUN_FLOATCHAT_ULTIMATE.py",       # Launcher
        "ULTIMATE_DEPLOYMENT_GUIDE.md",    # Complete guide
        "enhanced_indian_ocean_setup.py",  # Database setup
        "floatchat_indian_ocean_enhanced.db", # Database
        "requirements.txt",                 # Dependencies
        "main.py",                         # Enterprise architecture entry point
        "Dockerfile",                      # Production deployment
        "README.md",                       # Project overview
        "config.json",                     # Configuration (if exists)
        ".streamlit/",                     # Streamlit config
        "src/",                           # Enterprise source code
        "_ARCHIVE_OLD_IMPLEMENTATIONS/",   # Archived reference files
    ]
    
    summary = """
# 🧹 FloatChat Ultimate - Post-Cleanup Summary

## ✅ Essential Files Remaining:
"""
    
    for file_path in essential_files:
        if os.path.exists(file_path):
            summary += f"- ✅ {file_path}\n"
        else:
            summary += f"- ❌ {file_path} (missing)\n"
    
    summary += """
## 🎯 How to Use the Ultimate System:

### Quick Start:
```bash
python RUN_FLOATCHAT_ULTIMATE.py
```

### Manual Start:
```bash
streamlit run floatchat_ultimate.py
```

### Complete Guide:
Read `ULTIMATE_DEPLOYMENT_GUIDE.md` for full instructions.

## 📦 Archived Files:
- Reference implementations in `_ARCHIVE_OLD_IMPLEMENTATIONS/`
- Development documentation preserved
- Test results and analysis tools archived

## 🚀 Next Steps:
1. Test the ultimate system: `python RUN_FLOATCHAT_ULTIMATE.py`
2. Configure API keys if needed
3. Deploy for production use
4. Enjoy the unified, powerful FloatChat Ultimate!

---
**🌊 FloatChat Ultimate - Smart India Hackathon 2025 Final Solution**
"""
    
    with open("CLEANUP_SUMMARY.md", "w", encoding="utf-8") as f:
        f.write(summary)
    
    return summary

def main():
    """Main cleanup function"""
    print("🧹 FloatChat Ultimate - Project Cleanup")
    print("=" * 50)
    print("This script will clean up redundant files after creating the ultimate system")
    print()
    
    # Get files to clean
    redundant_files, temp_files = get_redundant_files()
    
    print(f"📊 Found {len(redundant_files)} redundant files to clean up")
    print(f"📊 Found {len(temp_files)} temp patterns to clean up")
    print()
    
    # Ask for confirmation
    response = input("🤔 Do you want to proceed? (y/n): ").lower().strip()
    if response != 'y':
        print("❌ Cleanup cancelled")
        return
    
    print("\n📦 Step 1: Archiving important reference files...")
    archived = archive_important_files()
    print(f"✅ Archived {archived} important files")
    
    print("\n🗑️  Step 2: Cleaning up redundant files...")
    cleaned = cleanup_files(redundant_files, temp_files, dry_run=False)
    print(f"✅ Cleaned up {cleaned} redundant files")
    
    print("\n📦 Step 3: Archiving PROJECT_ANALYSIS folder...")
    cleanup_project_analysis_folder()
    
    print("\n📋 Step 4: Creating cleanup summary...")
    create_cleanup_summary()
    print("✅ Created CLEANUP_SUMMARY.md")
    
    print("\n🎉 Cleanup Complete!")
    print("=" * 50)
    print("🌊 FloatChat Ultimate is now ready!")
    print("📖 Read ULTIMATE_DEPLOYMENT_GUIDE.md for instructions")
    print("🚀 Launch with: python RUN_FLOATCHAT_ULTIMATE.py")
    print()
    print("📦 Reference files archived in: _ARCHIVE_OLD_IMPLEMENTATIONS/")
    print("📋 See CLEANUP_SUMMARY.md for details")

if __name__ == "__main__":
    main()