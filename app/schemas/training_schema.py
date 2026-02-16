from .base_schema import BaseSchema


class TrainingSchema(BaseSchema):

    def fixed_columns_mapping(self):
        return {
            "Timestamp": "submitted_at",
            "Email Address": "email",
            "รหัสพนักงาน": "employee_id",
            "ชื่อเล่น": "nickname",
            "ชื่อ-นามสกุล": "full_name",
            "ตำแหน่งงาน": "position",
            "ประจำสาขา": "branch",
        }

    def table_name(self):
        return "training_questionnaires"
