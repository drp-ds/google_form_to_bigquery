from .base_schema import BaseSchema


class TrainingSchema(BaseSchema):

    def fixed_column_mapping(self):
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
    
class AnimalFarmSchema(BaseSchema):

    def fixed_column_mapping(self):
        return {
            "Timestamp": "submitted_at",
            "ชื่อลูกค้า": "customer_name",
            "เบอร์ลูกค้า": "customer_phone"
        }

    def table_name(self):
        return "animal_farm_questionnaires"
