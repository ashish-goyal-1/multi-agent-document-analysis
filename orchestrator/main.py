import sys
import argparse
from .manager import ManagerAgent
from .specialist import SpecialistAgent

def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Document Analysis System Client")
    parser.add_argument("query", nargs="?", help="The question you want to ask.")
    args = parser.parse_args()

    query = args.query
    if not query:
        print("Please provide a query argument.")
        print('Usage: python -m orchestrator.main "Your question here"')
        sys.exit(1)

    # 1. Manager Step
    manager = ManagerAgent()
    mgr_result = manager.process(query)
    
    context = mgr_result["context"]
    
    # 2. Specialist Step
    specialist = SpecialistAgent()
    final_answer = specialist.process(query, context)
    
    print("\n" + "="*50)
    print("FINAL ANSWER")
    print("="*50)
    print(final_answer)
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
