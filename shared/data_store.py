# shared/data_store.py

import json
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List
import csv


class DataStore:
    """Manage the central pricing_data.json file"""

    def __init__(self, file_path: str = "pricing_data.json"):
        self.file_path = Path(file_path)
        self.data = self._load()

    def _load(self) -> Dict:
        """Load existing data or create new structure"""
        if self.file_path.exists():
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return self._init_structure()

    def _init_structure(self) -> Dict:
        """Initialize empty data structure"""
        return {
            "project_info": {},
            "competitive_analysis": {},
            "cost_analysis": {},
            "financial_modeling": {},
            "segmentation": {},
            "optimization": {},
            "testing": {},
            "presentation": {},
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "agents_completed": []
            }
        }

    def save(self):
        """Save data to file"""
        self.data["metadata"]["updated_at"] = datetime.now().isoformat()
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def get(self, path: str, default: Any = None) -> Any:
        """Get value by dot notation path"""
        keys = path.split('.')
        value = self.data
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

    def set(self, path: str, value: Any):
        """Set value by dot notation path"""
        keys = path.split('.')
        data = self.data
        for key in keys[:-1]:
            if key not in data:
                data[key] = {}
            data = data[key]
        data[keys[-1]] = value
        self.save()

    def mark_agent_complete(self, agent_number: int):
        """Mark an agent as completed"""
        completed = self.data["metadata"].get("agents_completed", [])
        if agent_number not in completed:
            completed.append(agent_number)
            self.data["metadata"]["agents_completed"] = sorted(completed)
            self.save()

    def get_completed_agents(self) -> List[int]:
        """Get list of completed agent numbers"""
        return self.data["metadata"].get("agents_completed", [])

    def is_agent_complete(self, agent_number: int) -> bool:
        """Check if agent is completed"""
        return agent_number in self.get_completed_agents()

    def export_json(self, output_path: str):
        """Export data to JSON file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def export_csv(self, output_path: str):
        """Export pricing tables to CSV"""
        # Export final pricing structure if available
        pricing_structure = self.get("optimization.final_pricing_structure.plans", [])

        if pricing_structure:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Plan Name", "Price Monthly", "Price Yearly", "Target Segment", "Margin", "Features"])

                for plan in pricing_structure:
                    writer.writerow([
                        plan.get("name", ""),
                        plan.get("price_monthly", ""),
                        plan.get("price_yearly", ""),
                        plan.get("target_segment", ""),
                        plan.get("margin", ""),
                        ", ".join(plan.get("features_included", []))
                    ])

        return output_path
