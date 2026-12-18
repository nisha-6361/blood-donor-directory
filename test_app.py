import app


client = app.app.test_client()


def count(group="", location=""):
    return len(app.find_donors(group, location))
assert count() == 15
print("All donors:", count())
print("O+:", [r[1] for r in app.find_donors("O+", "")])
print("Mysuru:", [r[1] for r in app.find_donors("", "Mysuru")])
print("O+ in Mysuru:", [r[1] for r in app.find_donors("O+", "Mysuru")])
print("AB- in Hassan:", count("AB-", "Hassan"))
client.post("/update/3", data={"available": "Available"})
status = app.query("SELECT available FROM donors WHERE id=3")[0][0]
assert status == "Available" and count() == 15
print("Donor 3 after update:", status)
bad = client.post("/update/3", data={"available": "Maybe"})
assert bad.status_code == 400
print("Invalid status rejected:", bad.status_code)
print("Health:", client.get("/api/health").get_json())
