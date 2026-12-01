from dataclasses import dataclass


@dataclass(frozen=True)
class Dtc:
    code: int
    status: int


DTC_DESCRIPTIONS: dict[str, str] = {
    "P0010": "Intake Camshaft Position Actuator Circuit (Bank 1)",
    "P0011": "Intake Camshaft Timing Over-Advanced (Bank 1)",
    "P0012": "Intake Camshaft Timing Over-Retarded (Bank 1)",
    "P0016": "Crankshaft/Camshaft Position Correlation (Bank 1 Sensor A)",
    "P0030": "Heated Oxygen Sensor Heater Control Circuit (Bank 1 Sensor 1)",
    "P0036": "Heated Oxygen Sensor Heater Control Circuit (Bank 1 Sensor 2)",
    "P0087": "Fuel Rail/System Pressure Too Low",
    "P0088": "Fuel Rail/System Pressure Too High",
    "P0100": "Mass or Volume Air Flow Circuit",
    "P0101": "Mass or Volume Air Flow Circuit Range/Performance",
    "P0102": "Mass or Volume Air Flow Circuit Low Input",
    "P0103": "Mass or Volume Air Flow Circuit High Input",
    "P0104": "Mass or Volume Air Flow Circuit Intermittent",
    "P0105": "Manifold Absolute Pressure/Barometric Pressure Circuit",
    "P0106": "Manifold Absolute Pressure/Barometric Pressure Circuit Range/Performance",
    "P0107": "Manifold Absolute Pressure/Barometric Pressure Circuit Low Input",
    "P0108": "Manifold Absolute Pressure/Barometric Pressure Circuit High Input",
    "P0110": "Intake Air Temperature Sensor Circuit",
    "P0111": "Intake Air Temperature Sensor Circuit Range/Performance",
    "P0112": "Intake Air Temperature Sensor Circuit Low Input",
    "P0113": "Intake Air Temperature Sensor Circuit High Input",
    "P0115": "Engine Coolant Temperature Sensor Circuit",
    "P0116": "Engine Coolant Temperature Sensor Circuit Range/Performance",
    "P0117": "Engine Coolant Temperature Sensor Circuit Low Input",
    "P0118": "Engine Coolant Temperature Sensor Circuit High Input",
    "P0120": "Throttle Position Sensor Circuit",
    "P0121": "Throttle Position Sensor Circuit Range/Performance",
    "P0122": "Throttle Position Sensor Circuit Low Input",
    "P0123": "Throttle Position Sensor Circuit High Input",
    "P0130": "Oxygen Sensor Circuit (Bank 1 Sensor 1)",
    "P0131": "Oxygen Sensor Circuit Low Voltage (Bank 1 Sensor 1)",
    "P0132": "Oxygen Sensor Circuit High Voltage (Bank 1 Sensor 1)",
    "P0133": "Oxygen Sensor Circuit Slow Response (Bank 1 Sensor 1)",
    "P0134": "Oxygen Sensor Circuit No Activity Detected (Bank 1 Sensor 1)",
    "P0135": "Oxygen Sensor Heater Circuit (Bank 1 Sensor 1)",
    "P0136": "Oxygen Sensor Circuit (Bank 1 Sensor 2)",
    "P0137": "Oxygen Sensor Circuit Low Voltage (Bank 1 Sensor 2)",
    "P0138": "Oxygen Sensor Circuit High Voltage (Bank 1 Sensor 2)",
    "P0139": "Oxygen Sensor Circuit Slow Response (Bank 1 Sensor 2)",
    "P0140": "Oxygen Sensor Circuit No Activity Detected (Bank 1 Sensor 2)",
    "P0141": "Oxygen Sensor Heater Circuit (Bank 1 Sensor 2)",
    "P0170": "Fuel Trim Malfunction (Bank 1)",
    "P0171": "System Too Lean (Bank 1)",
    "P0172": "System Too Rich (Bank 1)",
    "P0200": "Injector Circuit",
    "P0201": "Injector Circuit - Cylinder 1",
    "P0202": "Injector Circuit - Cylinder 2",
    "P0203": "Injector Circuit - Cylinder 3",
    "P0204": "Injector Circuit - Cylinder 4",
    "P0300": "Random/Multiple Cylinder Misfire Detected",
    "P0301": "Cylinder 1 Misfire Detected",
    "P0302": "Cylinder 2 Misfire Detected",
    "P0303": "Cylinder 3 Misfire Detected",
    "P0304": "Cylinder 4 Misfire Detected",
    "P0305": "Cylinder 5 Misfire Detected",
    "P0306": "Cylinder 6 Misfire Detected",
    "P0307": "Cylinder 7 Misfire Detected",
    "P0308": "Cylinder 8 Misfire Detected",
    "P0325": "Knock Sensor 1 Circuit",
    "P0335": "Crankshaft Position Sensor A Circuit",
    "P0340": "Camshaft Position Sensor A Circuit",
    "P0350": "Ignition Coil Primary/Secondary Circuit",
    "P0400": "Exhaust Gas Recirculation Flow",
    "P0401": "Exhaust Gas Recirculation Flow Insufficient",
    "P0402": "Exhaust Gas Recirculation Flow Excessive",
    "P0420": "Catalyst System Efficiency Below Threshold (Bank 1)",
    "P0430": "Catalyst System Efficiency Below Threshold (Bank 2)",
    "P0440": "Evaporative Emission Control System",
    "P0442": "Evaporative Emission Control System Small Leak Detected",
    "P0443": "Evaporative Emission Control System Purge Control Valve Circuit",
    "P0455": "Evaporative Emission Control System Large Leak Detected",
    "P0456": "Evaporative Emission Control System Very Small Leak Detected",
    "P0500": "Vehicle Speed Sensor A",
    "P0505": "Idle Control System",
    "P0506": "Idle Control System RPM Lower Than Expected",
    "P0507": "Idle Control System RPM Higher Than Expected",
    "P0600": "Serial Communication Link",
    "P0601": "Internal Control Module Memory Checksum Error",
    "P0602": "Control Module Programming Error",
    "P0603": "Internal Control Module Keep-Alive Memory Error",
    "P0604": "Internal Control Module Random Access Memory Error",
    "P0605": "Internal Control Module Read-Only Memory Error",
    "P0606": "Control Module Processor Error",
    "P0700": "Transmission Control System",
    "P0705": "Transmission Range Sensor Circuit",
    "P0715": "Input/Turbine Speed Sensor Circuit",
    "P0720": "Output Speed Sensor Circuit",
    "P0730": "Incorrect Gear Ratio",
    "P0740": "Torque Converter Clutch Circuit",
    "P0750": "Shift Solenoid A",
    "P0755": "Shift Solenoid B",
    "P0760": "Shift Solenoid C",
    "C0035": "Left Front Wheel Speed Sensor Circuit",
    "C0040": "Right Front Wheel Speed Sensor Circuit",
    "C0045": "Left Rear Wheel Speed Sensor Circuit",
    "C0050": "Right Rear Wheel Speed Sensor Circuit",
    "C0110": "Pump Motor Circuit",
    "C0121": "Valve Relay Circuit",
    "C0265": "Electronic Brake Control Module Relay Circuit",
    "C0561": "System Disabled Information Stored",
    "B0001": "Driver Frontal Stage 1 Deployment Control",
    "B0002": "Driver Frontal Stage 2 Deployment Control",
    "B0010": "Passenger Frontal Stage 1 Deployment Control",
    "B0020": "Left Side Airbag Deployment Control",
    "B0050": "Driver Seat Belt Switch Circuit",
    "B1000": "ECU Malfunction",
    "U0001": "High Speed CAN Communication Bus",
    "U0002": "High Speed CAN Communication Bus Performance",
    "U0003": "High Speed CAN Communication Bus Open",
    "U0004": "High Speed CAN Communication Bus Low",
    "U0005": "High Speed CAN Communication Bus High",
    "U0073": "Control Module Communication Bus Off",
    "U0100": "Lost Communication With ECM/PCM A",
    "U0101": "Lost Communication With TCM",
    "U0121": "Lost Communication With ABS Control Module",
    "U0140": "Lost Communication With Body Control Module",
    "U0146": "Lost Communication With Gateway A",
    "U0151": "Lost Communication With Restraint Control Module",
    "U0155": "Lost Communication With Instrument Panel Cluster",
    "U0184": "Lost Communication With Radio",
    "U0401": "Invalid Data Received From ECM/PCM A",
    "U0402": "Invalid Data Received From TCM",
    "U0415": "Invalid Data Received From ABS Control Module",
    "U0422": "Invalid Data Received From Body Control Module",
}


def to_obd_code(code: int) -> str:
    if not 0 <= code <= 0xFFFFFF:
        raise ValueError("DTC must be a 3-byte value")

    raw = code >> 8
    prefix = "PCBU"[(raw >> 14) & 0x03]
    digit = (raw >> 12) & 0x03
    body = raw & 0x0FFF
    return f"{prefix}{digit}{body:03X}"


def describe_dtc(code: int) -> str | None:
    return DTC_DESCRIPTIONS.get(to_obd_code(code))


def status_label(status: int) -> str:
    if not 0 <= status <= 0xFF:
        raise ValueError("DTC status must be a single byte")

    active = bool(status & 0x01)
    saved = bool(status & 0x08)
    if active and saved:
        return "sa"
    if active:
        return "a"
    if saved:
        return "s"
    return ""


def parse_dtcs(records: bytes) -> list[Dtc]:
    if len(records) % 4:
        raise ValueError("DTC records must be 4 bytes each")

    return [
        Dtc(int.from_bytes(records[i:i + 3], "big"), records[i + 3])
        for i in range(0, len(records), 4)
    ]
