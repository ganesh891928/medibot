"""
Management command to load comprehensive disease and symptom data into the database
Run with: python manage.py load_medical_data
"""

import json
from django.core.management.base import BaseCommand
from chatbot_app.models import Symptom, Disease, DiseaseSymptom
from hospital_app.models import DiseaseSpecialtyMapping


SYMPTOMS_DATA = [
    # General Symptoms
    {"name": "Fever", "description": "High body temperature above 37.5°C", "category": "General", "severity": True},
    {"name": "Cough", "description": "Persistent coughing, dry or with mucus", "category": "Respiratory", "severity": False},
    {"name": "Sore Throat", "description": "Pain, itching, or irritation in the throat", "category": "Respiratory", "severity": False},
    {"name": "Fatigue", "description": "Extreme tiredness and lack of energy", "category": "General", "severity": False},
    {"name": "Body Aches", "description": "Muscle and joint pain throughout the body", "category": "General", "severity": False},
    {"name": "Headache", "description": "Pain in the head region", "category": "Neurological", "severity": False},
    {"name": "Dizziness", "description": "Feeling lightheaded or unbalanced", "category": "Neurological", "severity": False},
    {"name": "Nausea", "description": "Feeling sick or queasy", "category": "Gastrointestinal", "severity": False},
    {"name": "Vomiting", "description": "Expelling stomach contents", "category": "Gastrointestinal", "severity": True},
    {"name": "Diarrhea", "description": "Loose or watery stools", "category": "Gastrointestinal", "severity": False},
    
    # Respiratory Symptoms
    {"name": "Shortness of Breath", "description": "Difficulty breathing or feeling breathless", "category": "Respiratory", "severity": True},
    {"name": "Wheezing", "description": "Whistling sound while breathing", "category": "Respiratory", "severity": False},
    {"name": "Chest Pain", "description": "Pain or discomfort in the chest area", "category": "Cardiovascular", "severity": True},
    {"name": "Congestion", "description": "Blocked nasal passages", "category": "Respiratory", "severity": False},
    {"name": "Runny Nose", "description": "Nasal discharge or nasal flow", "category": "Respiratory", "severity": False},
    
    # Digestive Symptoms
    {"name": "Abdominal Pain", "description": "Pain or cramping in the stomach area", "category": "Gastrointestinal", "severity": False},
    {"name": "Bloating", "description": "Feeling of fullness or swelling in abdomen", "category": "Gastrointestinal", "severity": False},
    {"name": "Constipation", "description": "Difficulty in bowel movements", "category": "Gastrointestinal", "severity": False},
    {"name": "Loss of Appetite", "description": "Decreased desire to eat", "category": "Gastrointestinal", "severity": False},
    {"name": "Indigestion", "description": "Discomfort after eating", "category": "Gastrointestinal", "severity": False},
    
    # Skin Symptoms
    {"name": "Rash", "description": "Red, irritated, or inflamed skin", "category": "Dermatological", "severity": False},
    {"name": "Itching", "description": "Uncomfortable sensation causing desire to scratch", "category": "Dermatological", "severity": False},
    {"name": "Skin Redness", "description": "Red discoloration of the skin", "category": "Dermatological", "severity": False},
    {"name": "Hives", "description": "Raised, itchy welts on the skin", "category": "Dermatological", "severity": False},
    {"name": "Blisters", "description": "Fluid-filled sacs on the skin", "category": "Dermatological", "severity": False},
    
    # Neurological Symptoms
    {"name": "Memory Loss", "description": "Difficulty remembering information", "category": "Neurological", "severity": True},
    {"name": "Confusion", "description": "Mental state of uncertainty or disorientation", "category": "Neurological", "severity": True},
    {"name": "Numbness", "description": "Loss of sensation in a body part", "category": "Neurological", "severity": False},
    {"name": "Tingling", "description": "Prickling sensation in skin", "category": "Neurological", "severity": False},
    {"name": "Tremor", "description": "Involuntary shaking or trembling", "category": "Neurological", "severity": False},
    
    # Cardiovascular Symptoms
    {"name": "High Blood Pressure", "description": "Elevated blood pressure readings", "category": "Cardiovascular", "severity": True},
    {"name": "Low Blood Pressure", "description": "Reduced blood pressure readings", "category": "Cardiovascular", "severity": True},
    {"name": "Heart Palpitations", "description": "Feeling of irregular or rapid heartbeat", "category": "Cardiovascular", "severity": True},
    {"name": "Swelling in Legs", "description": "Edema or fluid retention in lower limbs", "category": "Cardiovascular", "severity": False},
    {"name": "Coldness in Extremities", "description": "Cold hands and feet", "category": "Cardiovascular", "severity": False},
    
    # Urinary/Reproductive Symptoms
    {"name": "Painful Urination", "description": "Pain or burning during urination", "category": "Urinary", "severity": False},
    {"name": "Frequent Urination", "description": "Need to urinate more often than normal", "category": "Urinary", "severity": False},
    {"name": "Cloudy Urine", "description": "Urine that appears cloudy or murky", "category": "Urinary", "severity": False},
    {"name": "Blood in Urine", "description": "Presence of blood in urine", "category": "Urinary", "severity": True},
    
    # Eye/ENT Symptoms
    {"name": "Eye Redness", "description": "Red or bloodshot appearance of eyes", "category": "Ophthalmological", "severity": False},
    {"name": "Blurred Vision", "description": "Loss of sharpness in vision", "category": "Ophthalmological", "severity": False},
    {"name": "Eye Discharge", "description": "Fluid or discharge from the eyes", "category": "Ophthalmological", "severity": False},
    {"name": "Ear Pain", "description": "Pain in the ear area", "category": "ENT", "severity": False},
    {"name": "Hearing Loss", "description": "Decreased ability to hear", "category": "ENT", "severity": False},
]

DISEASES_DATA = [
    # Infectious Diseases
    {
        "name": "Common Cold",
        "description": "A viral infection that affects the upper respiratory tract. It's one of the most common illnesses.",
        "risk_level": "LOW",
        "specialty": "General Practice",
        "treatment": "Rest, hydration, over-the-counter medications for symptom relief. Usually resolves in 7-10 days.",
        "when_to_see": "Seek medical attention if symptoms persist beyond 2 weeks or if you develop high fever, severe headache, or chest pain."
    },
    {
        "name": "Influenza (Flu)",
        "description": "A contagious respiratory illness caused by influenza virus. More severe than common cold.",
        "risk_level": "MODERATE",
        "specialty": "General Practice",
        "treatment": "Antiviral medications, rest, fluids, and fever management. Vaccination is preventive.",
        "when_to_see": "Seek immediate care if you experience difficulty breathing, chest pain, severe weakness, or symptoms worsening after initial improvement."
    },
    {
        "name": "COVID-19",
        "description": "A respiratory disease caused by the novel coronavirus SARS-CoV-2. Can range from mild to severe.",
        "risk_level": "MODERATE",
        "specialty": "General Practice",
        "treatment": "Supportive care, oxygen therapy if needed, antiviral medications. Vaccination provides prevention.",
        "when_to_see": "Seek emergency care if you have trouble breathing, persistent chest pain, confusion, or inability to wake."
    },
    {
        "name": "Pneumonia",
        "description": "Lung infection that causes inflammation in air sacs. Can be bacterial, viral, or fungal.",
        "risk_level": "HIGH",
        "specialty": "Pulmonology",
        "treatment": "Antibiotics for bacterial pneumonia, supportive care, oxygen therapy if needed. Vaccination can prevent some types.",
        "when_to_see": "Seek immediate medical attention. This is a serious condition requiring professional evaluation and treatment."
    },
    {
        "name": "Tuberculosis (TB)",
        "description": "A serious infectious disease caused by Mycobacterium tuberculosis affecting primarily the lungs.",
        "risk_level": "HIGH",
        "specialty": "Pulmonology",
        "treatment": "Long-term antibiotic therapy (6-9 months) with multiple drugs. Requires close monitoring.",
        "when_to_see": "If you have persistent cough for more than 3 weeks, blood in sputum, or fever lasting weeks."
    },
    {
        "name": "Urinary Tract Infection (UTI)",
        "description": "Bacterial infection of the urinary system including urethra, bladder, or kidneys.",
        "risk_level": "MODERATE",
        "specialty": "Urology",
        "treatment": "Antibiotics, hydration, and pain management. Most resolve within 1-2 weeks with treatment.",
        "when_to_see": "If you have fever with UTI symptoms, back pain, or symptoms persist after treatment."
    },
    {
        "name": "Typhoid Fever",
        "description": "Serious bacterial infection caused by Salmonella typhi, transmitted through contaminated food/water.",
        "risk_level": "HIGH",
        "specialty": "Internal Medicine",
        "treatment": "Specific antibiotics, supportive care, and hydration. Vaccination available for prevention.",
        "when_to_see": "Seek immediate medical care. This requires hospitalization and intensive monitoring."
    },
    {
        "name": "Malaria",
        "description": "Parasitic disease transmitted by mosquitoes, endemic in tropical regions.",
        "risk_level": "HIGH",
        "specialty": "Internal Medicine",
        "treatment": "Antimalarial medications depending on parasite type. Prevention with prophylaxis in endemic areas.",
        "when_to_see": "Seek emergency care if you have high fever, chills, and travel history from endemic areas."
    },
    
    # Respiratory Diseases
    {
        "name": "Asthma",
        "description": "Chronic respiratory condition characterized by airway inflammation and narrowing.",
        "risk_level": "MODERATE",
        "specialty": "Pulmonology",
        "treatment": "Inhaled medications (bronchodilators, corticosteroids), avoiding triggers, regular monitoring.",
        "when_to_see": "Seek emergency care during asthma attacks with severe breathing difficulty."
    },
    {
        "name": "Chronic Obstructive Pulmonary Disease (COPD)",
        "description": "Progressive lung disease including emphysema and chronic bronchitis, often from smoking.",
        "risk_level": "HIGH",
        "specialty": "Pulmonology",
        "treatment": "Smoking cessation, inhalers, oxygen therapy, pulmonary rehabilitation.",
        "when_to_see": "If experiencing severe shortness of breath or change in symptoms."
    },
    {
        "name": "Bronchitis",
        "description": "Inflammation of the bronchial tubes causing persistent cough and mucus production.",
        "risk_level": "MODERATE",
        "specialty": "Pulmonology",
        "treatment": "Supportive care, cough suppressants, bronchodilators, antibiotics if bacterial.",
        "when_to_see": "If cough persists more than 3 weeks or you develop fever and difficulty breathing."
    },
    {
        "name": "Sinusitis",
        "description": "Inflammation of the sinus cavities causing congestion, pain, and discharge.",
        "risk_level": "LOW",
        "specialty": "ENT",
        "treatment": "Decongestants, nasal sprays, saline irrigation, antibiotics if bacterial.",
        "when_to_see": "If symptoms persist more than 10 days or you develop fever with severe facial pain."
    },
    
    # Cardiovascular Diseases
    {
        "name": "Hypertension (High Blood Pressure)",
        "description": "Persistent elevation of blood pressure that increases risk of heart disease and stroke.",
        "risk_level": "HIGH",
        "specialty": "Cardiology",
        "treatment": "Lifestyle modifications, antihypertensive medications, regular monitoring.",
        "when_to_see": "Regular checkups recommended. Seek urgent care if blood pressure >180/120 with symptoms."
    },
    {
        "name": "Coronary Artery Disease (CAD)",
        "description": "Narrowing of coronary arteries due to plaque buildup, reducing blood flow to the heart.",
        "risk_level": "CRITICAL",
        "specialty": "Cardiology",
        "treatment": "Medications (statins, beta-blockers), lifestyle changes, angioplasty/stents if needed.",
        "when_to_see": "Seek emergency care for chest pain, shortness of breath, or signs of heart attack."
    },
    {
        "name": "Heart Attack (Myocardial Infarction)",
        "description": "Life-threatening condition where blood supply to heart muscle is blocked.",
        "risk_level": "CRITICAL",
        "specialty": "Cardiology",
        "treatment": "Emergency medical intervention including medications and revascularization procedures.",
        "when_to_see": "Call emergency services immediately for chest pain, shortness of breath, or heart attack symptoms."
    },
    {
        "name": "Stroke",
        "description": "Sudden loss of brain function due to blocked or ruptured blood vessels.",
        "risk_level": "CRITICAL",
        "specialty": "Neurology",
        "treatment": "Emergency thrombolytic therapy or thrombectomy, supportive care, rehabilitation.",
        "when_to_see": "Call emergency services immediately for facial drooping, arm weakness, or speech difficulty."
    },
    {
        "name": "Arrhythmia",
        "description": "Irregular heartbeat that can be rapid, slow, or irregular.",
        "risk_level": "MODERATE",
        "specialty": "Cardiology",
        "treatment": "Medications, pacemakers, or ablation therapy depending on type and severity.",
        "when_to_see": "If you experience palpitations, fainting, or chest discomfort."
    },
    {
        "name": "Heart Failure",
        "description": "Condition where the heart cannot pump enough blood to meet body's needs.",
        "risk_level": "HIGH",
        "specialty": "Cardiology",
        "treatment": "ACE inhibitors, beta-blockers, diuretics, device therapy in advanced cases.",
        "when_to_see": "Seek care for shortness of breath, swelling in legs, or unusual fatigue."
    },
    
    # Gastrointestinal Diseases
    {
        "name": "Gastroenteritis (Food Poisoning)",
        "description": "Stomach and intestine inflammation usually caused by viral or bacterial infection.",
        "risk_level": "MODERATE",
        "specialty": "Gastroenterology",
        "treatment": "Rest, hydration, bland diet, antiemetics, antibiotics if bacterial.",
        "when_to_see": "If you have severe dehydration, bloody stools, or symptoms lasting more than 3 days."
    },
    {
        "name": "Peptic Ulcer Disease",
        "description": "Open sores in stomach lining or duodenum causing pain and bleeding.",
        "risk_level": "MODERATE",
        "specialty": "Gastroenterology",
        "treatment": "Acid-suppressing medications, H. pylori eradication if infected, lifestyle changes.",
        "when_to_see": "For persistent stomach pain or if you vomit blood."
    },
    {
        "name": "Irritable Bowel Syndrome (IBS)",
        "description": "Chronic functional disorder affecting colon with abdominal pain and irregular bowel habits.",
        "risk_level": "LOW",
        "specialty": "Gastroenterology",
        "treatment": "Dietary modifications, stress management, medications for specific symptoms.",
        "when_to_see": "If symptoms persist or significantly impact daily life."
    },
    {
        "name": "Crohn's Disease",
        "description": "Chronic inflammatory bowel disease affecting any part of digestive tract.",
        "risk_level": "MODERATE",
        "specialty": "Gastroenterology",
        "treatment": "Anti-inflammatory medications, immunosuppressants, biological therapy, surgical intervention if needed.",
        "when_to_see": "For persistent diarrhea, abdominal pain, or blood in stool."
    },
    {
        "name": "Ulcerative Colitis",
        "description": "Chronic inflammation of colon and rectum causing diarrhea and rectal bleeding.",
        "risk_level": "MODERATE",
        "specialty": "Gastroenterology",
        "treatment": "5-ASA compounds, corticosteroids, immunosuppressants, surgery if medical therapy fails.",
        "when_to_see": "For bloody diarrhea, urgent bowel movements, or signs of dehydration."
    },
    {
        "name": "Constipation",
        "description": "Infrequent bowel movements with difficult passage of stool.",
        "risk_level": "LOW",
        "specialty": "General Practice",
        "treatment": "Increased fiber and water intake, physical activity, laxatives if needed.",
        "when_to_see": "If lasting more than 2 weeks or accompanied by severe pain."
    },
    {
        "name": "Diarrhea",
        "description": "Frequent passage of loose or watery stools.",
        "risk_level": "MODERATE",
        "specialty": "General Practice",
        "treatment": "Hydration, electrolyte replacement, dietary modifications, antimotility agents if appropriate.",
        "when_to_see": "If severe or lasting more than 2 days or with signs of dehydration."
    },
    
    # Metabolic and Endocrine Diseases
    {
        "name": "Diabetes Type 1",
        "description": "Autoimmune condition where pancreas cannot produce insulin.",
        "risk_level": "HIGH",
        "specialty": "Endocrinology",
        "treatment": "Insulin therapy, blood glucose monitoring, dietary management, exercise.",
        "when_to_see": "Regular endocrinology followup essential. Emergency care for diabetic ketoacidosis."
    },
    {
        "name": "Diabetes Type 2",
        "description": "Metabolic disorder characterized by insulin resistance and high blood glucose.",
        "risk_level": "MODERATE",
        "specialty": "Endocrinology",
        "treatment": "Lifestyle modifications, oral hypoglycemic agents, insulin if needed.",
        "when_to_see": "Regular monitoring recommended. Seek care for symptoms of hyperglycemia."
    },
    {
        "name": "Hyperthyroidism",
        "description": "Overactive thyroid gland producing excessive thyroid hormones.",
        "risk_level": "MODERATE",
        "specialty": "Endocrinology",
        "treatment": "Antithyroid drugs, beta-blockers, radioactive iodine, or thyroidectomy.",
        "when_to_see": "If experiencing rapid heartbeat, tremor, or significant weight loss."
    },
    {
        "name": "Hypothyroidism",
        "description": "Underactive thyroid gland producing insufficient thyroid hormones.",
        "risk_level": "MODERATE",
        "specialty": "Endocrinology",
        "treatment": "Thyroid hormone replacement therapy with regular TSH monitoring.",
        "when_to_see": "Regular endocrinology followup for medication adjustment."
    },
    {
        "name": "Obesity",
        "description": "Excessive body fat accumulation with BMI >30, associated with multiple health risks.",
        "risk_level": "HIGH",
        "specialty": "General Practice",
        "treatment": "Caloric restriction, physical activity, behavioral therapy, medications, bariatric surgery if needed.",
        "when_to_see": "For weight management program and risk factor assessment."
    },
    
    # Neurological Diseases
    {
        "name": "Migraine",
        "description": "Severe recurring headache often with visual disturbances and nausea.",
        "risk_level": "MODERATE",
        "specialty": "Neurology",
        "treatment": "Triptans, NSAIDs, preventive medications, lifestyle modifications.",
        "when_to_see": "If headaches are frequent or refractory to treatment."
    },
    {
        "name": "Epilepsy",
        "description": "Neurological disorder characterized by recurrent seizures.",
        "risk_level": "HIGH",
        "specialty": "Neurology",
        "treatment": "Antiepileptic drugs, seizure precautions, surgery if drug-resistant.",
        "when_to_see": "Seek emergency care during seizures. Regular neurology followup essential."
    },
    {
        "name": "Parkinson's Disease",
        "description": "Progressive neurodegenerative disease affecting movement control.",
        "risk_level": "HIGH",
        "specialty": "Neurology",
        "treatment": "Dopamine agonists, MAO inhibitors, levodopa, physical therapy.",
        "when_to_see": "Regular neurology management for medication optimization."
    },
    {
        "name": "Alzheimer's Disease",
        "description": "Progressive dementia causing memory loss and cognitive decline.",
        "risk_level": "HIGH",
        "specialty": "Neurology",
        "treatment": "Cholinesterase inhibitors, memantine, supportive care, caregiver support.",
        "when_to_see": "Regular neurology and geriatric followup for disease management."
    },
    {
        "name": "Multiple Sclerosis (MS)",
        "description": "Autoimmune disease affecting brain and spinal cord causing neurological symptoms.",
        "risk_level": "MODERATE",
        "specialty": "Neurology",
        "treatment": "Immunomodulatory therapy, symptomatic treatment, rehabilitation.",
        "when_to_see": "Regular neurology monitoring essential for disease management."
    },
    
    # Musculoskeletal Diseases
    {
        "name": "Osteoarthritis",
        "description": "Degenerative joint disease with cartilage loss causing pain and stiffness.",
        "risk_level": "MODERATE",
        "specialty": "Orthopedics",
        "treatment": "NSAIDs, physical therapy, weight management, joint injections, surgery if severe.",
        "when_to_see": "If pain significantly affects function or mobility."
    },
    {
        "name": "Rheumatoid Arthritis",
        "description": "Autoimmune inflammatory disease affecting joints and systemic organs.",
        "risk_level": "MODERATE",
        "specialty": "Rheumatology",
        "treatment": "DMARDs, biologics, NSAIDs, physical therapy, regular monitoring.",
        "when_to_see": "Early diagnosis and treatment essential for disease modification."
    },
    {
        "name": "Back Pain (Lumbar Pain)",
        "description": "Pain in lower back from various causes including muscle strain, disc disease.",
        "risk_level": "LOW",
        "specialty": "Orthopedics",
        "treatment": "Rest, physical therapy, NSAIDs, muscle relaxants, epidural injections if needed.",
        "when_to_see": "If severe, persistent, or with neurological symptoms."
    },
    {
        "name": "Osteoporosis",
        "description": "Reduced bone density and strength increasing fracture risk.",
        "risk_level": "MODERATE",
        "specialty": "Rheumatology",
        "treatment": "Calcium and vitamin D supplementation, bisphosphonates, hormone therapy, exercise.",
        "when_to_see": "Regular bone density screening recommended especially for postmenopausal women."
    },
    
    # Dermatological Diseases
    {
        "name": "Eczema (Dermatitis)",
        "description": "Chronic inflammatory skin condition with itching, redness, and inflammation.",
        "risk_level": "LOW",
        "specialty": "Dermatology",
        "treatment": "Moisturizers, topical corticosteroids, immunosuppressants, lifestyle modifications.",
        "when_to_see": "If affecting quality of life or not responding to basic treatment."
    },
    {
        "name": "Psoriasis",
        "description": "Autoimmune skin disease causing red, scaly patches.",
        "risk_level": "MODERATE",
        "specialty": "Dermatology",
        "treatment": "Topical treatments, phototherapy, systemic medications, biologics for severe cases.",
        "when_to_see": "For diagnosis and management of symptoms."
    },
    {
        "name": "Acne",
        "description": "Common skin condition with pimples, blackheads, and cysts.",
        "risk_level": "LOW",
        "specialty": "Dermatology",
        "treatment": "Topical retinoids, benzoyl peroxide, antibiotics, hormonal therapy, isotretinoin for severe.",
        "when_to_see": "For persistent severe acne or scarring concerns."
    },
    {
        "name": "Fungal Infection",
        "description": "Skin, nail, or mucous membrane infection caused by fungi.",
        "risk_level": "LOW",
        "specialty": "Dermatology",
        "treatment": "Topical or systemic antifungal medications depending on type and severity.",
        "when_to_see": "For diagnosis and appropriate antifungal treatment."
    },
    
    # Mental Health Diseases
    {
        "name": "Depression",
        "description": "Persistent mood disorder with sadness, loss of interest, and reduced function.",
        "risk_level": "MODERATE",
        "specialty": "Psychiatry",
        "treatment": "Antidepressants, psychotherapy, lifestyle modifications, support groups.",
        "when_to_see": "If experiencing persistent depressive symptoms or suicidal thoughts."
    },
    {
        "name": "Anxiety Disorder",
        "description": "Excessive worry and fear causing significant distress and functional impairment.",
        "risk_level": "MODERATE",
        "specialty": "Psychiatry",
        "treatment": "SSRIs, anxiolytics, cognitive behavioral therapy, relaxation techniques.",
        "when_to_see": "If anxiety significantly impacts daily functioning."
    },
    {
        "name": "Schizophrenia",
        "description": "Severe mental illness with psychotic symptoms including delusions and hallucinations.",
        "risk_level": "HIGH",
        "specialty": "Psychiatry",
        "treatment": "Antipsychotic medications, psychotherapy, social support, rehabilitation.",
        "when_to_see": "Urgent psychiatric evaluation for psychotic symptoms."
    },
    {
        "name": "Bipolar Disorder",
        "description": "Mood disorder with episodes of mania and depression.",
        "risk_level": "HIGH",
        "specialty": "Psychiatry",
        "treatment": "Mood stabilizers, antipsychotics, psychotherapy, regular monitoring.",
        "when_to_see": "For mood management and suicide risk assessment if indicated."
    },
    
    # Other Important Diseases
    {
        "name": "Allergies",
        "description": "Immune system reaction to harmless substances causing various symptoms.",
        "risk_level": "LOW",
        "specialty": "Allergy & Immunology",
        "treatment": "Antihistamines, decongestants, immunotherapy, allergen avoidance.",
        "when_to_see": "For severe allergic reactions (anaphylaxis) seek emergency care."
    },
    {
        "name": "Anemia",
        "description": "Reduced red blood cells or hemoglobin causing fatigue and weakness.",
        "risk_level": "MODERATE",
        "specialty": "Hematology",
        "treatment": "Iron supplementation, B12 injections, folate, treatment of underlying cause.",
        "when_to_see": "If experiencing severe fatigue, shortness of breath, or chest pain."
    },
    {
        "name": "Cancer",
        "description": "Malignant growth of cells that can affect various organs and systems.",
        "risk_level": "CRITICAL",
        "specialty": "Oncology",
        "treatment": "Surgery, chemotherapy, radiation, immunotherapy, targeted therapy depending on type.",
        "when_to_see": "Urgent oncology consultation for any cancer diagnosis."
    },
    {
        "name": "Kidney Disease",
        "description": "Progressive loss of kidney function affecting waste filtration.",
        "risk_level": "HIGH",
        "specialty": "Nephrology",
        "treatment": "Blood pressure control, diabetes management, dialysis if end-stage.",
        "when_to_see": "Regular nephrology monitoring essential for disease progression."
    },
    {
        "name": "Liver Disease (Hepatitis)",
        "description": "Inflammation of liver from viral infection, alcohol, or autoimmune causes.",
        "risk_level": "HIGH",
        "specialty": "Gastroenterology",
        "treatment": "Antiviral therapy for viral hepatitis, immunosuppression for autoimmune, lifestyle changes.",
        "when_to_see": "For jaundice, abdominal pain, or signs of liver dysfunction."
    },
]

DISEASE_SYMPTOMS_MAPPING = {
    "Common Cold": ["Sore Throat", "Cough", "Runny Nose", "Congestion", "Fatigue"],
    "Influenza (Flu)": ["Fever", "Cough", "Sore Throat", "Body Aches", "Fatigue", "Headache"],
    "COVID-19": ["Fever", "Cough", "Fatigue", "Loss of Appetite", "Shortness of Breath"],
    "Pneumonia": ["Fever", "Cough", "Shortness of Breath", "Chest Pain", "Fatigue"],
    "Tuberculosis (TB)": ["Cough", "Fever", "Fatigue", "Body Aches", "Chest Pain"],
    "Urinary Tract Infection (UTI)": ["Painful Urination", "Frequent Urination", "Cloudy Urine", "Fever"],
    "Typhoid Fever": ["Fever", "Abdominal Pain", "Diarrhea", "Fatigue", "Body Aches"],
    "Malaria": ["Fever", "Chills", "Fatigue", "Body Aches", "Headache"],
    "Asthma": ["Shortness of Breath", "Cough", "Wheezing", "Chest Pain"],
    "Chronic Obstructive Pulmonary Disease (COPD)": ["Shortness of Breath", "Cough", "Wheezing"],
    "Bronchitis": ["Cough", "Sore Throat", "Fatigue", "Shortness of Breath"],
    "Sinusitis": ["Congestion", "Sore Throat", "Headache", "Runny Nose"],
    "Hypertension (High Blood Pressure)": ["Headache", "Fatigue", "Chest Pain"],
    "Coronary Artery Disease (CAD)": ["Chest Pain", "Shortness of Breath"],
    "Heart Attack (Myocardial Infarction)": ["Chest Pain", "Shortness of Breath", "Dizziness"],
    "Stroke": ["Headache", "Dizziness", "Numbness", "Confusion"],
    "Arrhythmia": ["Heart Palpitations", "Dizziness", "Fatigue", "Shortness of Breath"],
    "Heart Failure": ["Shortness of Breath", "Fatigue", "Swelling in Legs"],
    "Gastroenteritis (Food Poisoning)": ["Nausea", "Vomiting", "Diarrhea", "Abdominal Pain", "Fever"],
    "Peptic Ulcer Disease": ["Abdominal Pain", "Nausea", "Loss of Appetite"],
    "Irritable Bowel Syndrome (IBS)": ["Abdominal Pain", "Diarrhea", "Constipation", "Bloating"],
    "Crohn's Disease": ["Abdominal Pain", "Diarrhea", "Fatigue", "Loss of Appetite"],
    "Ulcerative Colitis": ["Abdominal Pain", "Diarrhea", "Blood in Urine", "Fatigue"],
    "Constipation": ["Constipation", "Bloating", "Abdominal Pain"],
    "Diarrhea": ["Diarrhea", "Abdominal Pain", "Nausea"],
    "Diabetes Type 1": ["Fatigue", "Frequent Urination", "Loss of Appetite"],
    "Diabetes Type 2": ["Fatigue", "Frequent Urination", "Loss of Appetite"],
    "Hyperthyroidism": ["Fatigue", "Heart Palpitations", "Tremor"],
    "Hypothyroidism": ["Fatigue", "Headache", "Constipation"],
    "Obesity": ["Fatigue", "Shortness of Breath", "Swelling in Legs"],
    "Migraine": ["Headache", "Nausea", "Vomiting", "Dizziness"],
    "Epilepsy": ["Headache", "Dizziness", "Confusion"],
    "Parkinson's Disease": ["Tremor", "Fatigue", "Numbness"],
    "Alzheimer's Disease": ["Memory Loss", "Confusion", "Headache"],
    "Multiple Sclerosis (MS)": ["Numbness", "Tingling", "Fatigue", "Tremor"],
    "Osteoarthritis": ["Body Aches", "Numbness"],
    "Rheumatoid Arthritis": ["Body Aches", "Fatigue", "Numbness"],
    "Back Pain (Lumbar Pain)": ["Body Aches", "Numbness"],
    "Osteoporosis": ["Fatigue", "Body Aches"],
    "Eczema (Dermatitis)": ["Rash", "Itching", "Skin Redness"],
    "Psoriasis": ["Rash", "Itching", "Skin Redness"],
    "Acne": ["Rash", "Skin Redness"],
    "Fungal Infection": ["Rash", "Itching", "Skin Redness"],
    "Depression": ["Fatigue", "Headache", "Loss of Appetite"],
    "Anxiety Disorder": ["Headache", "Nausea", "Tremor"],
    "Schizophrenia": ["Confusion", "Headache"],
    "Bipolar Disorder": ["Fatigue", "Headache"],
    "Allergies": ["Rash", "Itching", "Congestion", "Sore Throat"],
    "Anemia": ["Fatigue", "Headache", "Dizziness"],
    "Cancer": ["Fever", "Fatigue", "Loss of Appetite"],
    "Kidney Disease": ["Fatigue", "Nausea", "Frequent Urination"],
    "Liver Disease (Hepatitis)": ["Fever", "Fatigue", "Nausea", "Abdominal Pain"],
}

SPECIALTY_MAPPINGS = [
    ("Common Cold", "General Practice", 5),
    ("Influenza (Flu)", "General Practice", 4),
    ("COVID-19", "General Practice", 4),
    ("Pneumonia", "Pulmonology", 1),
    ("Tuberculosis (TB)", "Pulmonology", 1),
    ("Urinary Tract Infection (UTI)", "Urology", 1),
    ("Typhoid Fever", "Internal Medicine", 2),
    ("Malaria", "Internal Medicine", 2),
    ("Asthma", "Pulmonology", 1),
    ("Chronic Obstructive Pulmonary Disease (COPD)", "Pulmonology", 1),
    ("Bronchitis", "Pulmonology", 2),
    ("Sinusitis", "ENT", 3),
    ("Hypertension (High Blood Pressure)", "Cardiology", 1),
    ("Coronary Artery Disease (CAD)", "Cardiology", 1),
    ("Heart Attack (Myocardial Infarction)", "Cardiology", 1),
    ("Stroke", "Neurology", 1),
    ("Arrhythmia", "Cardiology", 1),
    ("Heart Failure", "Cardiology", 1),
    ("Gastroenteritis (Food Poisoning)", "Gastroenterology", 2),
    ("Peptic Ulcer Disease", "Gastroenterology", 2),
    ("Irritable Bowel Syndrome (IBS)", "Gastroenterology", 3),
    ("Crohn's Disease", "Gastroenterology", 1),
    ("Ulcerative Colitis", "Gastroenterology", 1),
    ("Constipation", "General Practice", 5),
    ("Diarrhea", "General Practice", 4),
    ("Diabetes Type 1", "Endocrinology", 1),
    ("Diabetes Type 2", "Endocrinology", 1),
    ("Hyperthyroidism", "Endocrinology", 2),
    ("Hypothyroidism", "Endocrinology", 2),
    ("Obesity", "General Practice", 4),
    ("Migraine", "Neurology", 2),
    ("Epilepsy", "Neurology", 1),
    ("Parkinson's Disease", "Neurology", 1),
    ("Alzheimer's Disease", "Neurology", 1),
    ("Multiple Sclerosis (MS)", "Neurology", 1),
    ("Osteoarthritis", "Orthopedics", 2),
    ("Rheumatoid Arthritis", "Rheumatology", 1),
    ("Back Pain (Lumbar Pain)", "Orthopedics", 3),
    ("Osteoporosis", "Rheumatology", 2),
    ("Eczema (Dermatitis)", "Dermatology", 3),
    ("Psoriasis", "Dermatology", 2),
    ("Acne", "Dermatology", 4),
    ("Fungal Infection", "Dermatology", 3),
    ("Depression", "Psychiatry", 1),
    ("Anxiety Disorder", "Psychiatry", 1),
    ("Schizophrenia", "Psychiatry", 1),
    ("Bipolar Disorder", "Psychiatry", 1),
    ("Allergies", "Allergy & Immunology", 3),
    ("Anemia", "Hematology", 2),
    ("Cancer", "Oncology", 1),
    ("Kidney Disease", "Nephrology", 1),
    ("Liver Disease (Hepatitis)", "Gastroenterology", 1),
]


class Command(BaseCommand):
    help = 'Load comprehensive medical disease and symptom data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Loading medical data...'))
        
        # Load Symptoms
        self.stdout.write('Loading symptoms...')
        for symptom_data in SYMPTOMS_DATA:
            Symptom.objects.get_or_create(
                name=symptom_data['name'],
                defaults={
                    'description': symptom_data['description'],
                    'category': symptom_data['category'],
                    'severity_indicator': symptom_data['severity']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ {len(SYMPTOMS_DATA)} symptoms loaded'))
        
        # Load Diseases
        self.stdout.write('Loading diseases...')
        for disease_data in DISEASES_DATA:
            Disease.objects.get_or_create(
                name=disease_data['name'],
                defaults={
                    'description': disease_data['description'],
                    'risk_level': disease_data['risk_level'],
                    'specialty_required': disease_data['specialty'],
                    'treatment_overview': disease_data['treatment'],
                    'when_to_see_doctor': disease_data['when_to_see']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ {len(DISEASES_DATA)} diseases loaded'))
        
        # Create Disease-Symptom Mappings
        self.stdout.write('Creating disease-symptom relationships...')
        mapping_count = 0
        for disease_name, symptom_names in DISEASE_SYMPTOMS_MAPPING.items():
            try:
                disease = Disease.objects.get(name=disease_name)
                for i, symptom_name in enumerate(symptom_names):
                    try:
                        symptom = Symptom.objects.get(name=symptom_name)
                        # Correlation strength: first symptom is strongest
                        correlation = max(1.0 - (i * 0.1), 0.5)
                        DiseaseSymptom.objects.get_or_create(
                            disease=disease,
                            symptom=symptom,
                            defaults={'correlation_strength': correlation}
                        )
                        mapping_count += 1
                    except Symptom.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(f'Symptom not found: {symptom_name}')
                        )
            except Disease.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Disease not found: {disease_name}')
                )
        self.stdout.write(self.style.SUCCESS(f'✓ {mapping_count} disease-symptom mappings created'))
        
        # Create Disease-Specialty Mappings
        self.stdout.write('Creating disease-specialty mappings...')
        for disease_name, specialty_name, priority in SPECIALTY_MAPPINGS:
            DiseaseSpecialtyMapping.objects.get_or_create(
                disease_name=disease_name,
                specialty_name=specialty_name,
                defaults={'priority': priority}
            )
        self.stdout.write(self.style.SUCCESS(f'✓ {len(SPECIALTY_MAPPINGS)} disease-specialty mappings created'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ All medical data loaded successfully!'))
