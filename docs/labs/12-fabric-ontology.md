# Lab 12 (optional): A hospital ontology in Microsoft Fabric

**Time:** 2-3 hours. **Written:** January 2027, from Microsoft Learn.

> **Preview and verification status.** Fabric ontology is in preview, so labels and behaviour change. The steps below follow the documentation but have **not been run end to end in a live tenant**. Steps marked **(verify)** are ones the documentation did not fully describe. The data and the expected answers are tested offline.

## Objective
Give the hospital's data a shared business meaning, then let people explore it as a graph, ask questions in plain English, build visuals and connect an agent.

## Why an ontology
Tables store rows. An ontology says what they mean: a **Patient** *has an* **Admission**, which *requires a* **FollowUp**, which is *owed to* a **Department**. People and agents can then ask about the business without knowing table names or joins.

| Term | Meaning | Example |
|---|---|---|
| Entity type | A kind of business thing | Patient |
| Property | A fact about it | date of birth |
| Key | What identifies one instance | `patient_id` |
| Relationship type | A named link between entity types | `hasAdmission` |
| Data binding | Which table and column supplies a property | `patients.patient_name` |

## The model you will build
```mermaid
flowchart LR
  Department -->|employs| Clinician
  Department -->|runsWard| Ward
  Ward -->|containsBed| Bed
  Patient -->|hasAdmission| Admission
  Admission -->|occupiesBed| Bed
  Admission -->|attendedBy| Clinician
  Patient -->|hasAppointment| Appointment
  Appointment -->|seenBy| Clinician
  Appointment -->|bookedWith| Department
  Admission -->|requiresFollowUp| FollowUp
  FollowUp -->|owedTo| Department
  Admission -->|resultedIn| Prescription
  Prescription -->|prescribes| Medication
  Patient -->|hasTest| DiagnosticTest
  DiagnosticTest -->|performedAt| DiagnosticCentre
```

## Business questions you will answer
1. Which discharged patients still need a follow-up booked? (care gaps)
2. How many beds are occupied in each ward? (capacity)
3. Which patients were prescribed Apixaban? (medicine safety notice)
4. Dr. Priya Raman is away for 14 days. Which appointments are affected? (disruption)
5. Which test results are still outstanding, including at BrightLab from [Lab 11](11-a2a.md)? (diagnostics)
6. Which inpatients had oxygen saturation below 92? (monitoring)

These are operational questions about synthetic data. The lab gives no clinical advice.

---

## Part 0: Before you start

### Capacity and cost
You need a **paid Fabric capacity of F2 or higher**. The free Fabric trial does **not** support Fabric data agents (Part 8). A running F capacity is billed by the hour even when idle, so **pause it after the lab** (Part 13).

If you do not have one: in the [Azure portal](https://portal.azure.com), search **Microsoft Fabric**, create a capacity, choose **F2**, and put it in its **own** resource group, for example `rg-carecompanion-fabric`. **(verify)**

> The workshop teardown script deletes a whole resource group. A Fabric capacity inside `rg-carecompanion` would be deleted with it.

Use the same Microsoft Entra tenant for Azure and Fabric.

### Tenant settings (needs a Fabric administrator)
Go to **OneLake catalog > Govern > Configurations > Tenant settings** and enable:
- **Users can create Fabric items**
- **Users can create ontology (preview) items**
- For the data agent: **Users can use Copilot and other features powered by Azure OpenAI**, and any data agent setting your tenant shows. **(verify)**
- If your capacity is outside the EU Data Boundary and the US: the two **Data sent to Azure OpenAI can be processed / stored outside your capacity's geographic region...** settings. Check with your compliance team first.

Changes can take up to an hour.

## Part 1: Generate the data
In the repository folder, with the virtual environment:
```powershell
.\.venv\Scripts\python.exe scripts/generate_fabric_data.py
```
macOS or Linux: `.venv/bin/python scripts/generate_fabric_data.py`

This writes 13 CSV files and `answers.md` to `output/fabric`. Dates are relative to today, so generate on the day of the workshop. **Keep `answers.md` open**: it is how you check every result.

## Part 2: Create the workspace
1. Open https://app.fabric.microsoft.com and sign in.
2. In the navigation pane select **Workspaces**, then **New workspace**.
3. Name it `HappiestHospital-<your initials>`.
4. Expand **Advanced**, and under **Workspace type** choose your Fabric capacity.
5. Select **Apply**.

## Part 3: Create the lakehouse and load the tables
1. In the workspace select **+ New item > Lakehouse**. Name it `HospitalLakehouse`, keep **Lakehouse schemas** checked and select **Create**.
2. Select **Get data > Upload files** and upload every CSV in `output/fabric` **except** `vital_readings.csv`.
3. For each file: **... > Load to Tables > New table**. Keep the suggested name and settings (header row on, comma separator), then select **Load**.

You should have 12 tables: `departments`, `clinicians`, `patients`, `wards`, `beds`, `admissions`, `appointments`, `follow_ups`, `medications`, `prescriptions`, `diagnostic_centres`, `diagnostic_tests`.

**Checkpoint:** `patients` has 24 rows. IDs such as `P1001` are text columns.

## Part 4: Load monitor readings into an eventhouse
1. **+ New item > Eventhouse**, named `HospitalTelemetry`. A KQL database with the same name is created.
2. In the database select **Get data > Local file**, create a **New table** named `vital_readings`, and upload `vital_readings.csv`.
3. Check that `recorded_at` is `datetime`, `heart_rate` and `oxygen_saturation` are numbers, and `admission_id` is `string`.
4. **First visual.** In a KQL queryset run:
```kusto
vital_readings
| project recorded_at, admission_id, oxygen_saturation
| render timechart
```
One line drops below 92 near the end of the six hours.

## Part 5: Create the ontology
1. In the workspace select **+ New item > Ontology (preview)**.
2. Name it `HappiestHospitalOntology`, set the location to your workspace and select **Create**.

## Part 6: Create entity types and bind data
For each row of the table below:
1. **Home > + Add > Entity type**, type the name, select **Add**.
2. On the entity, choose **... > Bind data** (or **Bind data** on the Configure tab).
3. Under **Data sources** select **+ > OneLake catalog**, expand `HospitalLakehouse > Schemas`, pick the table and **Select**.
4. Under **Entity type** select **Properties**. Keep the column names as property names, then select **Create**. If Fabric offers an existing property with the same name and type (for example `patient_id`), reuse it.
5. Select **Define entity type key**, pick the key column and **Save**. Set the display name property if the page offers it. **(verify)**

| Entity type | Table | Key | Display name |
|---|---|---|---|
| Department | `departments` | `department_id` | `department_name` |
| Clinician | `clinicians` | `clinician_id` | `clinician_name` |
| Patient | `patients` | `patient_id` | `patient_name` |
| Ward | `wards` | `ward_id` | `ward_name` |
| Bed | `beds` | `bed_id` | `bed_label` |
| Admission | `admissions` | `admission_id` | `admission_id` |
| Appointment | `appointments` | `appointment_id` | `appointment_id` |
| FollowUp | `follow_ups` | `follow_up_id` | `follow_up_id` |
| Medication | `medications` | `medication_id` | `medication_name` |
| Prescription | `prescriptions` | `prescription_id` | `prescription_id` |
| DiagnosticCentre | `diagnostic_centres` | `centre_id` | `centre_name` |
| DiagnosticTest | `diagnostic_tests` | `test_id` | `test_name` |

Rules to remember: keys must be text or whole numbers, tables must be managed Delta tables, and column mapping is not supported (the generated column names avoid it).

## Part 7: Create relationship types
For each row: **Home > + Add > Relationship type**, enter the **Name**, **Origin entity type** and **Target entity type**, select **Add**. Then choose **Property 1** on the origin side and on the target side, and **Save**.

| Name | Origin | Target | Origin property = target property |
|---|---|---|---|
| `employs` | Department | Clinician | `department_id` |
| `runsWard` | Department | Ward | `department_id` |
| `containsBed` | Ward | Bed | `ward_id` |
| `hasAdmission` | Patient | Admission | `patient_id` |
| `occupiesBed` | Admission | Bed | `bed_id` |
| `attendedBy` | Admission | Clinician | `clinician_id` |
| `hasAppointment` | Patient | Appointment | `patient_id` |
| `seenBy` | Appointment | Clinician | `clinician_id` |
| `bookedWith` | Appointment | Department | `department_id` |
| `requiresFollowUp` | Admission | FollowUp | `admission_id` |
| `owedTo` | FollowUp | Department | `department_id` |
| `resultedIn` | Admission | Prescription | `admission_id` |
| `prescribes` | Prescription | Medication | `medication_id` |
| `hasTest` | Patient | DiagnosticTest | `patient_id` |
| `performedAt` | DiagnosticTest | DiagnosticCentre | `centre_id` |

The same definitions are in [ontology_spec.json](../../fabric/ontology_spec.json).

### Add the monitor readings to Admission (time series)
1. On **Admission** choose **Bind data > + > OneLake catalog**.
2. Pick `HospitalTelemetry` > `vital_readings` and **Select**.
3. Set **Relationship with primary data source** to `admission_id` on both sides.
4. Under **Properties** include `heart_rate` and `oxygen_saturation`, with `recorded_at` as the timestamp **(verify: the label of the timestamp selector)**, then **Save**.

**Checkpoint:** switch the canvas view (upper right) to **Full ontology**. You should see 12 entity types and 15 relationships.

## Part 8: Explore and visualise the graph
1. Open an entity: **Entity type > Open details > Instances**. Check that Patient shows 24 instances.
2. Select **Home > Manage > Graph**. Follow **Review validation**, **Select entities**, **Choose what to project**, **Continue**, **Projection summary**, **Materialize**.
3. Wait for **Graph materialized** and a **Complete** refresh status.
4. In the graph model select **Query > Query now**, and use the **Components** pane or type GQL.

**(verify)** Node and edge labels should match your entity and relationship names; if a query finds nothing, build it once from the Components pane and compare.

Care gaps:
```gql
MATCH (p:Patient)-[:hasAdmission]->(:Admission)-[:requiresFollowUp]->(f:FollowUp)-[:owedTo]->(d:Department)
FILTER f.booking_status = 'not booked'
RETURN p.patient_name, d.department_name, f.due_date
```
Bed occupancy:
```gql
MATCH (a:Admission)-[:occupiesBed]->(b:Bed)<-[:containsBed]-(w:Ward)
FILTER a.admission_status = 'inpatient'
LET ward = w.ward_name
RETURN ward, count(*) AS occupied
GROUP BY ward
```
Apixaban:
```gql
MATCH (p:Patient)-[:hasAdmission]->(:Admission)-[:resultedIn]->(:Prescription)-[:prescribes]->(m:Medication)
FILTER m.medication_name = 'Apixaban'
RETURN DISTINCT p.patient_name
```
Dr. Raman's appointments:
```gql
MATCH (p:Patient)-[:hasAppointment]->(a:Appointment)-[:seenBy]->(c:Clinician)
FILTER c.clinician_name = 'Dr. Priya Raman'
RETURN p.patient_name, a.appointment_id, a.appointment_date
ORDER BY a.appointment_date
```
Outstanding tests:
```gql
MATCH (p:Patient)-[:hasTest]->(t:DiagnosticTest)-[:performedAt]->(c:DiagnosticCentre)
FILTER t.test_status <> 'final'
RETURN p.patient_name, t.test_name, t.test_status, c.centre_name
```

The graph does not refresh by itself. After changing data: **Home > Manage > Graph**, the circular arrow on **Last refresh**, then **Continue**.

## Part 9: Ask in plain English with a data agent
1. **+ New item**, on **All items** search **Fabric data agent**, and name it `HospitalOperationsAgent`.
2. Choose **Add** for the data source, pick `HappiestHospitalOntology` from the OneLake catalog.
3. Select **Data agent instructions** and paste:
```text
You answer operational questions for hospital staff using the hospital ontology.
Support group by in GQL.
"Care gap" means a FollowUp whose booking_status is "not booked".
"Current inpatient" means an Admission whose admission_status is "inpatient".
"Outstanding test" means a DiagnosticTest whose test_status is not "final".
Give names, not only IDs. Never give medical advice or interpret readings.
```
4. Ask the six business questions and compare with `answers.md`. Question 4: add "between today and 14 days from today".
5. Select **Publish** and enter a description.

Answers can differ in wording or be incomplete. Open the query steps to see what was run. Question 6 uses the time series and may need rephrasing. **(verify)**

## Part 10: Build a Power BI report
The ontology gives meaning; a report gives a dashboard over the same lakehouse.
1. In the workspace choose **New item > Semantic model > OneLake catalog**, pick `HospitalLakehouse`, name it `HospitalModel`, select all 12 tables and **OK**.
2. In web modelling (switch to editing mode), create many-to-one relationships on the ID columns, following the table in Part 7. Leave out any that Power BI reports as ambiguous.
3. Create a new report from the model and add **(verify labels)**:

| Visual | Fields |
|---|---|
| Clustered bar: occupied beds by ward | `wards[ward_name]`, count of `beds[bed_id]`, filter `bed_status = occupied` |
| Table: care gaps | patient, department, `due_date`, filter `booking_status = not booked` |
| Card: outstanding tests | count of `test_id`, filter `test_status` not `final` |
| Column: appointments by department | `departments[department_name]`, count of `appointment_id` |

4. Save the report as `Hospital operations`.

## Part 11: Connect agents to the ontology (MCP)
The ontology has its own MCP server (preview). Copy the two IDs from the ontology's browser address:
`https://app.fabric.microsoft.com/groups/<workspace-ID>/ontologies/<ontology-ID>`

### From VS Code
Create `.vscode/mcp.json` with **Add Server > HTTP**, using this address, and sign in when asked:
```text
https://api.fabric.microsoft.com/v1/mcp/dataPlane/workspaces/<workspace-ID>/items/<ontology-ID>/ontologyEndpoint
```
Start the server and ask a business question in agent mode.

### From the CareCompanion code
Uses your Foundry model from [Lab 0](00-setup.md) and your own sign-in:
```powershell
$env:FABRIC_WORKSPACE_ID = "<workspace-ID>"
```
```powershell
$env:FABRIC_ONTOLOGY_ID = "<ontology-ID>"
```
```powershell
.\.venv\Scripts\python.exe labs/lab12_ontology_mcp.py
```
Expected: a list of discovered tools, then answers matching questions 1 and 3. **(verify: not yet run against a live ontology)** The endpoint is subject to change, and service principals are not supported.

## Part 12 (optional): Ontology agent and rules
- **Home > Ontology agent** opens in Plan mode. Ask it to explain the model, or to suggest missing properties. Switch to Act mode only when you want changes applied.
- **Home > + Add > Rule**: name it `Overdue follow-up`, define it as a follow-up that is not booked and past its due date, and link FollowUp.

## Part 13: Clean up
1. Delete the workspace (**Workspace settings**, remove the workspace). This deletes the lakehouse, eventhouse, ontology, agent and report. **(verify label)**
2. **Pause the capacity:** Azure portal > **Microsoft Fabric** > your capacity > **Pause** > **Yes**. Delete it if you no longer need it.

## 10-minute demo
| Min | Show | Say |
|---|---|---|
| 1 | Ontology canvas, full view | This is the hospital in business language, not tables |
| 2 | One Patient instance | Each thing and its links come from governed data |
| 3 | Care-gap graph query | One path across four entity types finds who was missed |
| 5 | Data agent: beds, Apixaban, Dr. Raman | Staff ask in plain English |
| 7 | KQL time chart, then the low-oxygen question | Live signals attach to the same business objects |
| 8 | Power BI report | The same data as a dashboard |
| 9 | VS Code or the lab script over MCP | Agents outside Fabric can use the same meaning |

## Troubleshooting
| Symptom | Fix |
|---|---|
| Cannot create an ontology | Check both tenant settings and that the workspace uses an F capacity. |
| A binding shows no data | Use managed tables, not external tables; check for column mapping. |
| Entity graph does not load | Column names with spaces or `, ; { } ( ) =` switch on column mapping. Regenerate and reload. |
| Graph misses new rows | Refresh it manually (Part 8). |
| Data agent cannot aggregate | Keep `Support group by in GQL` in its instructions. |
| Data agent is not available | Trial capacities do not support it; use F2 or higher. |
| MCP returns 401 | Sign in as a user with access to the ontology, not a service principal. |

## Learn more
- [What is ontology (preview)?](https://learn.microsoft.com/fabric/iq/ontology/overview)
- [Ontology tutorial](https://learn.microsoft.com/fabric/iq/ontology/tutorial-0-introduction)
- [Bind data](https://learn.microsoft.com/fabric/iq/ontology/how-to-bind-data)
- [Ontology MCP server](https://learn.microsoft.com/fabric/iq/ontology/how-to-use-ontology-mcp-server)
- [Create a data agent](https://learn.microsoft.com/fabric/data-science/how-to-create-data-agent)
- [GQL language guide](https://learn.microsoft.com/fabric/graph/gql-language-guide)
