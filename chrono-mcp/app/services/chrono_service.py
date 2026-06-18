from datetime import datetime, timedelta
from recognizers_date_time import DateTimeRecognizer, Culture

class ChronoService:
    @staticmethod
    def resolve_natural_language(text: str) -> dict:
        """Nutzt Microsoft Recognizers, um deutsche Freitexte in SQL-Datumsspannen zu übersetzen."""
        try:
            # Microsoft NLP-Erkennung für Deutsch (Culture.German)
            results = DateTimeRecognizer.recognize_datetime(text, Culture.German)
            
            if not results:
                return {"status": "error", "message": f"Der Text '{text}' konnte zeitlich nicht eingeordnet werden."}
            
            # Das erste erkannte Zeit-Objekt extrahieren
            first_result = results[0]
            values = first_result.resolution.get("values", [])
            
            if not values:
                return {"status": "error", "message": "Keine validen Datumswerte gefunden."}
            
            # Microsoft liefert oft mehrere Interpretationen, wir nehmen die erste
            val = values[0]
            val_type = val.get("type") # z.B. "daterange", "date", "datetime"
            
            sql_start = None
            sql_end = None
            
            # FALL 1: Es ist eine Zeitspanne (z.B. "letzte 3 Tage", "letztes Jahr")
            if val_type in ["daterange", "datetimerange"]:
                sql_start = val.get("start")
                sql_end = val.get("end")
                # Wenn es nur ein Datum ohne Uhrzeit ist, machen wir es präzise für SQL
                if " " not in sql_start:
                    sql_start += " 00:00:00"
                if " " not in sql_end:
                    sql_end += " 23:59:59"
                    
            # FALL 2: Es ist ein einzelner Zeitpunkt (z.B. "gestern", "14. März")
            elif val_type in ["date", "datetime"]:
                single_date = val.get("value")
                sql_start = f"{single_date} 00:00:00"
                sql_end = f"{single_date} 23:59:59"
                
            if sql_start and sql_end:
                return {
                    "status": "success",
                    "nlp_type": val_type,
                    "recognized_text": first_result.text,
                    "sql_start": sql_start,
                    "sql_end": sql_end
                }
                
            return {"status": "error", "message": "Datumsformat-Typ wird noch nicht unterstützt."}
            
        except Exception as e:
            return {"status": "error", "message": f"Interner Fehler: {str(e)}"}
