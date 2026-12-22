
import argparse
import json
import random
import uuid

from datetime import datetime, timezone


WARDS = ["WARD_A", "WARD_B", "WARD_C", "ICU"]

OBSERVATIONS = [
    ("heart-rate", "beats/min", 40, 160),
    ("body-temperature", "Cel", 35.0, 41.0),
    ("oxygen-saturation", "%", 70, 100),
    ("respiratory-rate", "breaths/min", 8, 40),
]


def generate_hl7():
    message_id = str(uuid.uuid4())
    patient_id = f"SYNTH-{random.randint(1000, 9999)}"
    ward = random.choice(WARDS)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d%H%M%S"
    )

    observation = random.choice(OBSERVATIONS)
    code, unit, minimum, maximum = observation
    value = round(random.uniform(minimum, maximum), 1)

    message = (
        f"MSH|^~\\&|PULSEBRIDGE|{ward}|RECEIVER|HOSPITAL|"
        f"{timestamp}||ORU^R01|{message_id}|P|2.5\r"
        f"PID|1||{patient_id}^^^PULSEBRIDGE\r"
        f"PV1|1|I|{ward}^ROOM_101^BED_1\r"
        f"OBX|1|NM|{code}||{value}|{unit}"
    )

    return {
        "message_id": message_id,
        "message_type": "HL7",
        "payload": message,
        "ward": ward,
        "patient_id": patient_id,
        "generated_at": timestamp
    }


def generate_fhir():
    message_id = str(uuid.uuid4())
    patient_id = f"SYNTH-{random.randint(1000, 9999)}"
    ward = random.choice(WARDS)

    observation = random.choice(OBSERVATIONS)
    code, unit, minimum, maximum = observation
    value = round(random.uniform(minimum, maximum), 1)

    resource = {
        "resourceType": "Observation",
        "id": message_id,
        "status": "final",
        "subject": {
            "reference": f"Patient/{patient_id}"
        },
        "code": {
            "text": code
        },
        "valueQuantity": {
            "value": value,
            "unit": unit
        },
        "effectiveDateTime": datetime.now(
            timezone.utc
        ).isoformat(),
        "extension": [
            {
                "url": "https://example.org/fhir/StructureDefinition/synthetic-ward",
                "valueString": ward
            }
        ]
    }

    return {
        "message_id": message_id,
        "message_type": "FHIR",
        "payload": resource,
        "ward": ward,
        "patient_id": patient_id,
        "generated_at": datetime.now(timezone.utc).isoformat()
    }


def generate_message(message_type):
    if message_type == "HL7":
        return generate_hl7()

    return generate_fhir()


def main():
    parser = argparse.ArgumentParser(
        description="PulseBridge synthetic healthcare generator"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=100
    )

    parser.add_argument(
        "--type",
        choices=["HL7", "FHIR", "MIXED"],
        default="MIXED"
    )

    parser.add_argument(
        "--output",
        default="synthetic_messages.jsonl"
    )

    parser.add_argument(
        "--malformed-rate",
        type=float,
        default=0.0
    )

    parser.add_argument(
        "--duplicate-rate",
        type=float,
        default=0.0
    )

    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be greater than zero")

    if not 0 <= args.malformed_rate <= 1:
        parser.error("--malformed-rate must be between 0 and 1")

    if not 0 <= args.duplicate_rate <= 1:
        parser.error("--duplicate-rate must be between 0 and 1")

    messages = []
    previous = []

    for _ in range(args.count):

        if previous and random.random() < args.duplicate_rate:
            message = dict(random.choice(previous))
        else:
            message_type = (
                random.choice(["HL7", "FHIR"])
                if args.type == "MIXED"
                else args.type
            )

            message = generate_message(message_type)
            previous.append(message)

        if random.random() < args.malformed_rate:
            message["payload"] = (
                "INVALID_PAYLOAD"
                if message["message_type"] == "HL7"
                else {"invalid": True}
            )

        messages.append(message)

    with open(args.output, "w", encoding="utf-8") as file:
        for message in messages:
            file.write(json.dumps(message) + "\n")

    print(f"Generated {len(messages)} messages")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
