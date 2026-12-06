"""Веб-сервер FastAPI + uvicorn для учёта животных."""
from __future__ import annotations

import os
import sys
from typing import Optional

from fastapi import FastAPI, Form, Request, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data.repository import repo
from reports.passport import generate_pet_passport
from reports.vaccinations_xlsx import generate_vaccination_schedule
from reports.referral_pdf import generate_analysis_referral

app = FastAPI(title="Учёт животных в ветеринарной клинике")
BASE = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "owners_count": len(repo.list_owners()),
            "pets_count": len(repo.list_pets()),
            "appointments_count": len(repo.list_appointments()),
            "vaccinations_count": len(repo.list_vaccinations()),
            "billing": repo.get_pet_billing()
        },
    )


# ========== API ==========
@app.get("/api/owners")
def api_owners(q: str = ""):
    return repo.list_owners(q)


@app.post("/api/owners")
def api_add_owner(payload: dict):
    return repo.add_owner(payload)


@app.put("/api/owners/{owner_id}")
def api_update_owner(owner_id: int, payload: dict):
    return repo.update_owner(owner_id, payload)


@app.delete("/api/owners/{owner_id}")
def api_delete_owner(owner_id: int):
    return {"ok": repo.delete_owner(owner_id)}


@app.get("/api/pets")
def api_pets(q: str = ""):
    return repo.list_pets(q)


@app.post("/api/pets")
def api_add_pet(payload: dict):
    return repo.add_pet(payload)


@app.put("/api/pets/{pet_id}")
def api_update_pet(pet_id: int, payload: dict):
    return repo.update_pet(pet_id, payload)


@app.delete("/api/pets/{pet_id}")
def api_delete_pet(pet_id: int):
    return {"ok": repo.delete_pet(pet_id)}


@app.get("/api/appointments")
def api_appointments(q: str = ""):
    return repo.list_appointments(q)


@app.post("/api/appointments")
def api_add_appointment(payload: dict):
    return repo.add_appointment(payload)


@app.put("/api/appointments/{appointment_id}")
def api_update_appointment(appointment_id: int, payload: dict):
    return repo.update_appointment(appointment_id, payload)


@app.delete("/api/appointments/{appointment_id}")
def api_delete_appointment(appointment_id: int):
    return {"ok": repo.delete_appointment(appointment_id)}


@app.get("/api/vaccinations")
def api_vaccinations(pet_id: Optional[int] = None, q: str = ""):
    return repo.list_vaccinations(pet_id=pet_id, search=q)


@app.post("/api/vaccinations")
def api_add_vaccination(payload: dict):
    return repo.add_vaccination(payload)


@app.put("/api/vaccinations/{vaccination_id}")
def api_update_vaccination(vaccination_id: int, payload: dict):
    return repo.update_vaccination(vaccination_id, payload)


@app.delete("/api/vaccinations/{vaccination_id}")
def api_delete_vaccination(vaccination_id: int):
    return {"ok": repo.delete_vaccination(vaccination_id)}


@app.get("/api/billing")
def api_billing(pet_id: Optional[int] = None):
    return repo.get_pet_billing(pet_id)


@app.get("/api/doctors")
def api_doctors():
    return repo.list_doctors()


@app.get("/api/vaccines")
def api_vaccines():
    return repo.list_vaccines()


# ========== HTML pages ==========
@app.get("/owners", response_class=HTMLResponse)
def owners_page(request: Request, q: str = ""):
    return templates.TemplateResponse(
        request,
        "owners.html",
        {
            "owners": repo.list_owners(q), "q": q
        },
    )


@app.post("/owners/add")
def owners_add(
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    address: str = Form(""),
):
    repo.add_owner({"full_name": full_name, "phone": phone, "email": email or None, "address": address or None})
    return RedirectResponse("/owners", status_code=303)


@app.get("/owners/edit/{owner_id}", response_class=HTMLResponse)
def owners_edit_page(request: Request, owner_id: int):
    owner = repo.get_owner(owner_id)
    if not owner:
        return RedirectResponse("/owners", status_code=303)
    return templates.TemplateResponse(
        request,
        "owner_edit.html",
        {"owner": owner},
    )


@app.post("/owners/edit/{owner_id}")
def owners_edit(
    owner_id: int,
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    address: str = Form(""),
):
    repo.update_owner(
        owner_id,
        {"full_name": full_name, "phone": phone, "email": email or None, "address": address or None},
    )
    return RedirectResponse("/owners", status_code=303)


@app.post("/owners/delete/{owner_id}")
def owners_delete(owner_id: int):
    repo.delete_owner(owner_id)
    return RedirectResponse("/owners", status_code=303)


@app.post("/owners/import")
async def owners_import(file: UploadFile = File(...)):
    path = os.path.join(ROOT, "exports", file.filename or "owners.csv")
    with open(path, "wb") as f:
        f.write(await file.read())
    repo.import_owners_csv(path)
    return RedirectResponse("/owners", status_code=303)


@app.get("/pets", response_class=HTMLResponse)
def pets_page(request: Request, q: str = ""):
    return templates.TemplateResponse(
        request,
        "pets.html",
        {
            "pets": repo.list_pets(q), "owners": repo.list_owners(), "q": q
        },
    )


@app.post("/pets/add")
def pets_add(
    owner_id: int = Form(...),
    name: str = Form(...),
    species: str = Form(...),
    breed: str = Form(""),
    gender: str = Form(...),
    birth_date: str = Form(""),
    color: str = Form(""),
    coat_marks: str = Form(""),
    stamp: str = Form(""),
    chip_number: str = Form(""),
):
    repo.add_pet(
        {
            "owner_id": owner_id,
            "name": name,
            "species": species,
            "breed": breed or None,
            "gender": gender,
            "birth_date": birth_date or None,
            "color": color or None,
            "coat_marks": coat_marks or None,
            "stamp": stamp or None,
            "chip_number": chip_number or None,
        }
    )
    return RedirectResponse("/pets", status_code=303)


@app.get("/pets/edit/{pet_id}", response_class=HTMLResponse)
def pets_edit_page(request: Request, pet_id: int):
    pet = repo.get_pet(pet_id)
    if not pet:
        return RedirectResponse("/pets", status_code=303)
    return templates.TemplateResponse(
        request,
        "pet_edit.html",
        {"pet": pet, "owners": repo.list_owners()},
    )


@app.post("/pets/edit/{pet_id}")
def pets_edit(
    pet_id: int,
    owner_id: int = Form(...),
    name: str = Form(...),
    species: str = Form(...),
    breed: str = Form(""),
    gender: str = Form(...),
    birth_date: str = Form(""),
    color: str = Form(""),
    coat_marks: str = Form(""),
    stamp: str = Form(""),
    chip_number: str = Form(""),
):
    repo.update_pet(
        pet_id,
        {
            "owner_id": owner_id,
            "name": name,
            "species": species,
            "breed": breed or None,
            "gender": gender,
            "birth_date": birth_date or None,
            "color": color or None,
            "coat_marks": coat_marks or None,
            "stamp": stamp or None,
            "chip_number": chip_number or None,
        },
    )
    return RedirectResponse("/pets", status_code=303)


@app.post("/pets/delete/{pet_id}")
def pets_delete(pet_id: int):
    repo.delete_pet(pet_id)
    return RedirectResponse("/pets", status_code=303)


@app.get("/appointments", response_class=HTMLResponse)
def appointments_page(request: Request, q: str = ""):
    return templates.TemplateResponse(
        request,
        "appointments.html",
        {
            "appointments": repo.list_appointments(q),
            "pets": repo.list_pets(),
            "doctors": repo.list_doctors(),
            "q": q
        },
    )


@app.post("/appointments/add")
def appointments_add(
    pet_id: int = Form(...),
    doctor_id: int = Form(...),
    appointment_date: str = Form(...),
    reason: str = Form(...),
    status: str = Form("Запланирован"),
):
    repo.add_appointment(
        {
            "pet_id": pet_id,
            "doctor_id": doctor_id,
            "appointment_date": appointment_date.replace("T", " "),
            "reason": reason,
            "status": status,
            "price": 0,
            "paid": False,
        }
    )
    return RedirectResponse("/appointments", status_code=303)


@app.get("/appointments/edit/{appointment_id}", response_class=HTMLResponse)
def appointments_edit_page(request: Request, appointment_id: int):
    item = repo.get_appointment(appointment_id)
    if not item:
        return RedirectResponse("/appointments", status_code=303)
    return templates.TemplateResponse(
        request,
        "appointment_edit.html",
        {
            "item": item,
            "pets": repo.list_pets(),
            "doctors": repo.list_doctors(),
        },
    )


@app.post("/appointments/edit/{appointment_id}")
def appointments_edit(
    appointment_id: int,
    pet_id: int = Form(...),
    doctor_id: int = Form(...),
    appointment_date: str = Form(...),
    reason: str = Form(...),
    diagnosis: str = Form(""),
    status: str = Form("Запланирован"),
    price: float = Form(0),
    paid: Optional[str] = Form(None),
):
    repo.update_appointment(
        appointment_id,
        {
            "pet_id": pet_id,
            "doctor_id": doctor_id,
            "appointment_date": appointment_date.replace("T", " "),
            "reason": reason,
            "diagnosis": diagnosis or None,
            "status": status,
            "price": price,
            "paid": paid is not None,
        },
    )
    return RedirectResponse("/appointments", status_code=303)


@app.post("/appointments/delete/{appointment_id}")
def appointments_delete(appointment_id: int):
    repo.delete_appointment(appointment_id)
    return RedirectResponse("/appointments", status_code=303)


@app.get("/vaccinations", response_class=HTMLResponse)
def vaccinations_page(request: Request, q: str = ""):
    return templates.TemplateResponse(
        request,
        "vaccinations.html",
        {
            "vaccinations": repo.list_vaccinations(search=q),
            "pets": repo.list_pets(),
            "vaccines": repo.list_vaccines(),
            "q": q
        },
    )


@app.post("/vaccinations/add")
def vaccinations_add(
    pet_id: int = Form(...),
    vaccine_id: int = Form(...),
    vaccination_date: str = Form(...),
    batch_number: str = Form(""),
):
    repo.add_vaccination(
        {
            "pet_id": pet_id,
            "vaccine_id": vaccine_id,
            "vaccination_date": vaccination_date,
            "batch_number": batch_number or None,
            "price": 0,
            "paid": False,
        }
    )
    return RedirectResponse("/vaccinations", status_code=303)


@app.get("/vaccinations/edit/{vaccination_id}", response_class=HTMLResponse)
def vaccinations_edit_page(request: Request, vaccination_id: int):
    item = repo.get_vaccination(vaccination_id)
    if not item:
        return RedirectResponse("/vaccinations", status_code=303)
    return templates.TemplateResponse(
        request,
        "vaccination_edit.html",
        {
            "item": item,
            "pets": repo.list_pets(),
            "vaccines": repo.list_vaccines(),
        },
    )


@app.post("/vaccinations/edit/{vaccination_id}")
def vaccinations_edit(
    vaccination_id: int,
    pet_id: int = Form(...),
    vaccine_id: int = Form(...),
    vaccination_date: str = Form(...),
    next_due_date: str = Form(""),
    batch_number: str = Form(""),
    price: float = Form(0),
    paid: Optional[str] = Form(None),
):
    repo.update_vaccination(
        vaccination_id,
        {
            "pet_id": pet_id,
            "vaccine_id": vaccine_id,
            "vaccination_date": vaccination_date,
            "next_due_date": next_due_date or None,
            "batch_number": batch_number or None,
            "price": price,
            "paid": paid is not None,
        },
    )
    return RedirectResponse("/vaccinations", status_code=303)


@app.post("/vaccinations/delete/{vaccination_id}")
def vaccinations_delete(vaccination_id: int):
    repo.delete_vaccination(vaccination_id)
    return RedirectResponse("/vaccinations", status_code=303)


@app.get("/reports", response_class=HTMLResponse)
def reports_page(request: Request):
    return templates.TemplateResponse(
        request,
        "reports.html",
        {
            "pets": repo.list_pets(), "billing": repo.get_pet_billing()
        },
    )


@app.get("/reports/passport/{pet_id}")
def report_passport(pet_id: int):
    path = generate_pet_passport(pet_id)
    return FileResponse(path, filename=os.path.basename(path))


@app.get("/reports/xlsx")
def report_xlsx(pet_id: Optional[int] = None):
    path = generate_vaccination_schedule(pet_id)
    return FileResponse(path, filename=os.path.basename(path))


@app.get("/reports/pdf/{pet_id}")
def report_pdf(pet_id: int):
    path = generate_analysis_referral(pet_id)
    return FileResponse(path, filename=os.path.basename(path))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("web.main:app", host="127.0.0.1", port=8000, reload=True)
