import requests
import json
import struct
import minimalmodbus
import serial
import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Global variable to track the last email sent time
last_email_sent_time = None

def send_email(Total_KW, avg_pf, meter_id):
    """Send an email notification when conditions are met."""
    sender_email = "greenfusioniots@gmail.com"  # Replace with your email
    sender_password = "gqfr oufo wjuh xhcw"       # Replace with your email password
    receiver_email = "sriharshakrk@gmail.com"  # Replace with recipient email

    subject = f"Power Factor Alert for Meter {meter_id}"
    body = (
        f"Alert!\n\n"
        f"The power factor for Meter {meter_id} is below the threshold.\n"
        f"Current Avg: {Total_KW}\n"
        f"Power Factor (Avg_PF): {avg_pf}\n\n"
        f"Please take corrective actions."
    )

    # Create the email
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        # Establish a secure session and send the email
        with smtplib.SMTP("smtp.gmail.com", 587) as server:  # Use your email provider's SMTP server
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
            print("Alert email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {str(e)}")

def unpack_meter_data(x, y):
    """Unpack two 16-bit values into a single float and format it to 3 decimal places."""
    a = struct.pack('HH', x, y)
    b = struct.unpack('f', a)[0]
    return f"{b:.3f}"  # Format to 3 decimal places

def read_and_send_meter_data():
    """Read data from meters and send to the server."""
    global last_email_sent_time  # Use the global variable to track email timestamps
    base_url = 'http://52.66.189.51:4000/api/sensordata1'
    meters = [1]
    instruments = []

    # Initialize instruments for all meters
    for meter in meters:
        instrument = minimalmodbus.Instrument('COM3', meter)
        instrument.serial.baudrate = 9600
        instrument.serial.bytesize = 8
        instrument.serial.parity = serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 1
        instrument.mode = minimalmodbus.MODE_RTU
        instruments.append(instrument)

    # Process each meter
    for instrument in instruments:
        try:
            meter_id = instrument.address
            time_now = datetime.datetime.now()
            test_reg = instrument.read_registers(0, 125, 4)

            # Unpack data
            Voltage_V1N = unpack_meter_data(int(test_reg[0]), int(test_reg[1]))
            Voltage_V2N = unpack_meter_data(int(test_reg[2]), int(test_reg[3]))
            Voltage_V3N = unpack_meter_data(int(test_reg[4]), int(test_reg[5]))
            Avg_PF = unpack_meter_data(int(test_reg[54]), int(test_reg[55]))
            Total_KW = unpack_meter_data(int(test_reg[42]), int(test_reg[43]))
            Voltage_V12 = unpack_meter_data(int(test_reg[8]), int(test_reg[9]))
            Voltage_V23 = unpack_meter_data(int(test_reg[10]), int(test_reg[11]))
            Voltage_V31 = unpack_meter_data(int(test_reg[12]), int(test_reg[13]))
            Current_I1 = unpack_meter_data(int(test_reg[16]), int(test_reg[17]))
            Current_I2 = unpack_meter_data(int(test_reg[18]), int(test_reg[19]))
            Current_I3 = unpack_meter_data(int(test_reg[20]), int(test_reg[21]))
            Total_KVA = unpack_meter_data(int(test_reg[44]), int(test_reg[45]))
            Total_KVAR = unpack_meter_data(int(test_reg[46]), int(test_reg[47]))
            Frequency = unpack_meter_data(int(test_reg[56]), int(test_reg[57]))
            TotalNet_KWH = unpack_meter_data(int(test_reg[58]), int(test_reg[59]))
            TotalNet_KVAH = unpack_meter_data(int(test_reg[60]), int(test_reg[61]))
            TotalNet_KVARH = unpack_meter_data(int(test_reg[62]), int(test_reg[63]))
            Neutral_Current = unpack_meter_data(int(test_reg[122]), int(test_reg[123]))


            # Log the data
            print(f"Time: {time_now}, Meter: {meter_id}, Avg_PF: {Avg_PF}, Total_KW: {Total_KW}, Voltage_V1N: {Voltage_V1N}, Voltage_V2N: {Voltage_V2N}, Voltage_V3N: {Voltage_V3N}, Voltage_V12: {Voltage_V12}, Voltage_V23: {Voltage_V23}, Voltage_V31: {Voltage_V31}, Current_I1: {Current_I1}, Current_I2: {Current_I2}, Current_I3: {Current_I3}, Total_KVA: {Total_KVA}, Total_KVAR: {Total_KVAR}, Frequency: {Frequency}, TotalNet_KWH: {TotalNet_KWH}, TotalNet_KVAH: {TotalNet_KVAH}, TotalNet_KVARH: {TotalNet_KVARH}, Neutral_Current: {Neutral_Current}")

            # Check if both power conditions are met and email time condition is met
            if float(Total_KW) > 10 and float(Avg_PF) < 9.5:
                if last_email_sent_time is None or (time_now - last_email_sent_time).total_seconds() >= 3600:
                    # Send email and update the last email sent time
                    print("mail sent succesfully")
                    send_email(Total_KW, Avg_PF, meter_id)
                    last_email_sent_time = time_now  # Update the last email sent time
            else:
                print("Condition not met: No email sent.")

            # Send data to the server
            data_to_send = {
                f"time_meter_{meter_id}": str(time_now),
                f"meter_{meter_id}": meter_id,
                f"Avg_PF_meter_{meter_id}": Avg_PF,
                f"Total_KW_meter_{meter_id}": Total_KW,
                f"Voltage_V1N_meter_{meter_id}": Voltage_V1N,
                f"Voltage_V2N_meter_{meter_id}": Voltage_V2N,
                f"Voltage_V3N_meter_{meter_id}": Voltage_V3N,
                f"Voltage_V12_meter_{meter_id}": Voltage_V12,
                f"Voltage_V23_meter_{meter_id}": Voltage_V23,
                f"Voltage_V31_meter_{meter_id}": Voltage_V31,
                f"Current_I1_meter_{meter_id}": Current_I1,
                f"Current_I2_meter_{meter_id}": Current_I2,
                f"Current_I3_meter_{meter_id}": Current_I3,
                f"Total_KVA_meter_{meter_id}": Total_KVA,
                f"Total_KVAR_meter_{meter_id}": Total_KVAR,
                f"Frequency_meter_{meter_id}": Frequency,
                f"TotalNet_KWH_meter_{meter_id}": TotalNet_KWH,
                f"TotalNet_KVAH_meter_{meter_id}": TotalNet_KVAH,
                f"TotalNet_KVARH_meter_{meter_id}": TotalNet_KVARH,
                f"Neutral_Current_meter_{meter_id}": Neutral_Current,

            }

            try:
                response = requests.post(base_url, json=data_to_send)
                if response.status_code == 200:
                    print(f"Data for meter {meter_id} successfully sent!")
                else:
                    print(f"Failed to send data for meter {meter_id}. Status code: {response.status_code}")
            except requests.RequestException as e:
                print(f"An error occurred while sending data for meter {meter_id}: {e}")

        except Exception as e:
            print(f"Exception occurred while reading meter {instrument.address}: {str(e)}")

# Call the function directly
print("Reading meter data...")
read_and_send_meter_data()