"""报修管理模块 — JSON文件存储，不依赖数据库新表"""
import json
import os
from datetime import date

REPAIR_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'repairs.json')


class RepairManager:
    """报修记录管理，数据持久化到本地JSON文件"""

    def __init__(self):
        self._records = self._load()
        self._next_id = self._records[-1]["repair_id"] + 1 if self._records else 1

    def _load(self):
        if os.path.exists(REPAIR_FILE):
            with open(REPAIR_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def _save(self):
        with open(REPAIR_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._records, f, ensure_ascii=False, indent=2)

    def get_all(self):
        return self._records

    def get_by_room(self, room_id):
        return [r for r in self._records if r["room_id"] == room_id]

    def add(self, room_id, room_no, building_name, description):
        record = {
            "repair_id": self._next_id,
            "room_id": room_id,
            "room_no": room_no,
            "building_name": building_name,
            "description": description,
            "status": "待处理",
            "report_date": str(date.today()),
            "finish_date": None
        }
        self._next_id += 1
        self._records.append(record)
        self._save()
        return record

    def update(self, repair_id, **kwargs):
        for r in self._records:
            if r["repair_id"] == repair_id:
                for k, v in kwargs.items():
                    if k in r:
                        r[k] = v
                self._save()
                return True
        return False

    def delete(self, repair_id):
        self._records = [r for r in self._records if r["repair_id"] != repair_id]
        self._save()

    def delete_by_room(self, room_id):
        self._records = [r for r in self._records if r["room_id"] != room_id]
        self._save()
