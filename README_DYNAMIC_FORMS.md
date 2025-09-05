# 📋 Sistema de Formularios Dinámicos - dj-appointments

## 🎯 Descripción

Sistema de formularios dinámicos que permite crear cuestionarios personalizados por tipo de cita médica. Los formularios se generan dinámicamente en el backend y se consumen desde Angular frontend.

## 🏗️ Arquitectura

```
DynamicForm (Formulario)
    └── FormField (Campos)
        └── FormResponse (Respuestas del paciente)
```

## 📊 Modelos

### DynamicForm
Formulario asociado a un tipo de cita específico.

```python
{
    "id": 1,
    "name": "Evaluación Pre-quirúrgica",
    "description": "Formulario de evaluación antes de cirugía",
    "appointment_type": 2,
    "is_active": true,
    "order": 1
}
```

### FormField
Campos del formulario con validaciones.

```python
{
    "id": 1,
    "field_name": "edad",
    "field_type": "number",
    "label": "Edad del paciente",
    "is_required": true,
    "options": null,
    "min_value": 18,
    "max_value": 120
}
```

### FormResponse
Respuestas del paciente almacenadas en JSON.

```python
{
    "appointment": 1,
    "form": 1,
    "responses": {
        "edad": 35,
        "sintomas": ["dolor_cabeza", "mareos"],
        "historia_familiar": "Diabetes en padre"
    }
}
```

## 🔧 Configuración

### 1. Ejecutar Migraciones

```bash
cd dj-diiwo-backend
python manage.py makemigrations dj_appointments
python manage.py migrate
```

### 2. URLs

Agregar a `dj-appointments/urls.py`:

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from dj_appointments.presentation.v1.viewsets import (
    AppointmentViewSet,
    DynamicFormViewSet,
    FormFieldViewSet,
    FormResponseViewSet
)

router = DefaultRouter()
router.register(r'appointments', AppointmentViewSet)
router.register(r'dynamic-forms', DynamicFormViewSet)
router.register(r'form-fields', FormFieldViewSet)
router.register(r'form-responses', FormResponseViewSet)

urlpatterns = [
    path('api/v1/', include(router.urls)),
]
```

## 🚀 Uso desde Angular

### 1. Obtener Formularios por Tipo de Cita

```typescript
// Angular Service
getFormsByAppointmentType(appointmentTypeId: number) {
  return this.http.get(`/api/v1/dynamic-forms/by_appointment_type/?appointment_type_id=${appointmentTypeId}`);
}
```

**Response:**
```json
{
  "appointment_type_id": 2,
  "forms": [
    {
      "id": 1,
      "name": "Evaluación Pre-quirúrgica",
      "description": "Formulario de evaluación",
      "appointmentTypeId": 2,
      "appointmentTypeName": "Consulta Especializada",
      "fields": [
        {
          "name": "edad",
          "type": "number",
          "label": "Edad del paciente",
          "required": true,
          "validation": {
            "min": 18,
            "max": 120
          },
          "formControl": {
            "value": null,
            "disabled": false
          }
        },
        {
          "name": "sintomas",
          "type": "multiselect",
          "label": "Síntomas principales",
          "required": true,
          "options": [
            {"value": "dolor_cabeza", "label": "Dolor de cabeza"},
            {"value": "mareos", "label": "Mareos"},
            {"value": "nauseas", "label": "Náuseas"}
          ],
          "formControl": {
            "value": [],
            "disabled": false
          }
        }
      ]
    }
  ]
}
```

### 2. Crear Formulario Dinámico en Angular

```typescript
export class DynamicFormComponent implements OnInit {
  dynamicForm: FormGroup;
  formConfig: any;

  constructor(private fb: FormBuilder, private appointmentService: AppointmentService) {}

  ngOnInit() {
    this.loadFormConfig();
  }

  loadFormConfig() {
    this.appointmentService.getFormsByAppointmentType(this.appointmentTypeId)
      .subscribe(response => {
        this.formConfig = response.forms[0]; // Primer formulario
        this.buildForm();
      });
  }

  buildForm() {
    const group: any = {};

    this.formConfig.fields.forEach(field => {
      const validators = [];
      
      if (field.required) {
        validators.push(Validators.required);
      }
      
      if (field.validation.min) {
        validators.push(Validators.min(field.validation.min));
      }
      
      if (field.validation.max) {
        validators.push(Validators.max(field.validation.max));
      }

      group[field.name] = [field.formControl.value, validators];
    });

    this.dynamicForm = this.fb.group(group);
  }

  onSubmit() {
    if (this.dynamicForm.valid) {
      const formResponse = {
        appointment: this.appointmentId,
        form: this.formConfig.id,
        responses: this.dynamicForm.value
      };

      this.appointmentService.submitFormResponse(formResponse)
        .subscribe(response => {
          console.log('Formulario enviado exitosamente');
        });
    }
  }
}
```

### 3. Template Angular

```html
<div *ngIf="formConfig" class="dynamic-form">
  <h3>{{ formConfig.name }}</h3>
  <p>{{ formConfig.description }}</p>

  <form [formGroup]="dynamicForm" (ngSubmit)="onSubmit()">
    <div *ngFor="let field of formConfig.fields" class="form-field">
      
      <!-- Campo de Texto -->
      <div *ngIf="field.type === 'text'" class="field-group">
        <label>{{ field.label }} <span *ngIf="field.required">*</span></label>
        <input 
          type="text" 
          [formControlName]="field.name"
          [placeholder]="field.helpText">
      </div>

      <!-- Campo Numérico -->
      <div *ngIf="field.type === 'number'" class="field-group">
        <label>{{ field.label }} <span *ngIf="field.required">*</span></label>
        <input 
          type="number" 
          [formControlName]="field.name"
          [min]="field.validation.min"
          [max]="field.validation.max">
      </div>

      <!-- Select Simple -->
      <div *ngIf="field.type === 'select'" class="field-group">
        <label>{{ field.label }} <span *ngIf="field.required">*</span></label>
        <select [formControlName]="field.name">
          <option value="">Seleccione una opción</option>
          <option 
            *ngFor="let option of field.options" 
            [value]="option.value">
            {{ option.label }}
          </option>
        </select>
      </div>

      <!-- Multi-select con Checkboxes -->
      <div *ngIf="field.type === 'multiselect'" class="field-group">
        <label>{{ field.label }} <span *ngIf="field.required">*</span></label>
        <div class="checkbox-group">
          <label *ngFor="let option of field.options" class="checkbox-item">
            <input 
              type="checkbox" 
              [value]="option.value"
              (change)="onCheckboxChange($event, field.name)">
            {{ option.label }}
          </label>
        </div>
      </div>

      <!-- Campo Booleano -->
      <div *ngIf="field.type === 'boolean'" class="field-group">
        <label class="checkbox-label">
          <input 
            type="checkbox" 
            [formControlName]="field.name">
          {{ field.label }}
        </label>
      </div>

      <!-- Escala 1-10 -->
      <div *ngIf="field.type === 'scale'" class="field-group">
        <label>{{ field.label }} <span *ngIf="field.required">*</span></label>
        <div class="scale-group">
          <span>1</span>
          <input 
            type="range" 
            [formControlName]="field.name"
            [min]="field.validation.min || 1"
            [max]="field.validation.max || 10"
            step="1">
          <span>{{ field.validation.max || 10 }}</span>
          <div class="scale-value">Valor: {{ dynamicForm.get(field.name)?.value }}</div>
        </div>
      </div>

      <!-- Errores -->
      <div *ngIf="dynamicForm.get(field.name)?.errors && dynamicForm.get(field.name)?.touched" 
           class="error-message">
        <span *ngIf="dynamicForm.get(field.name)?.errors?.['required']">
          {{ field.label }} es obligatorio
        </span>
        <span *ngIf="dynamicForm.get(field.name)?.errors?.['min']">
          Valor mínimo: {{ field.validation.min }}
        </span>
        <span *ngIf="dynamicForm.get(field.name)?.errors?.['max']">
          Valor máximo: {{ field.validation.max }}
        </span>
      </div>

    </div>

    <button type="submit" [disabled]="!dynamicForm.valid" class="submit-btn">
      Enviar Formulario
    </button>
  </form>
</div>
```

### 4. Manejo de Multi-select

```typescript
onCheckboxChange(event: any, fieldName: string) {
  const control = this.dynamicForm.get(fieldName);
  const currentValue = control?.value || [];
  
  if (event.target.checked) {
    currentValue.push(event.target.value);
  } else {
    const index = currentValue.indexOf(event.target.value);
    if (index > -1) {
      currentValue.splice(index, 1);
    }
  }
  
  control?.setValue([...currentValue]);
}
```

## 🔗 Endpoints API

### Formularios

```bash
# Listar todos los formularios
GET /api/v1/dynamic-forms/

# Obtener formularios por tipo de cita
GET /api/v1/dynamic-forms/by_appointment_type/?appointment_type_id=2

# Obtener configuración de formulario específico
GET /api/v1/dynamic-forms/{id}/config/

# Crear formulario
POST /api/v1/dynamic-forms/
{
  "name": "Evaluación Pre-operatoria",
  "description": "Formulario de evaluación",
  "appointment_type": 2,
  "is_active": true,
  "order": 1
}
```

### Campos de Formulario

```bash
# Listar campos
GET /api/v1/form-fields/?form=1

# Crear campo
POST /api/v1/form-fields/
{
  "form": 1,
  "field_name": "edad",
  "field_type": "number",
  "label": "Edad del paciente",
  "is_required": true,
  "min_value": 18,
  "max_value": 120,
  "order": 1
}
```

### Respuestas

```bash
# Crear respuesta
POST /api/v1/form-responses/
{
  "appointment": 1,
  "form": 1,
  "responses": {
    "edad": 35,
    "sintomas": ["dolor_cabeza", "mareos"],
    "historia_familiar": "Diabetes en padre"
  }
}

# Obtener respuestas por cita
GET /api/v1/form-responses/by_appointment/?appointment_id=1
```

### Citas con Formularios

```bash
# Obtener cita con formularios disponibles y completados
GET /api/v1/appointments/{id}/with_forms/
```

**Response:**
```json
{
  "id": 1,
  "provider_name": "Dr. García",
  "appointment_type_name": "Consulta Especializada",
  "available_forms": [
    {
      "id": 1,
      "name": "Evaluación Pre-quirúrgica",
      "fields": [...]
    }
  ],
  "completed_forms": [
    {
      "id": 1,
      "form_name": "Evaluación Pre-quirúrgica",
      "responses": {...},
      "completed_at": "2023-12-01T10:30:00Z"
    }
  ]
}
```

## 📝 Tipos de Campo Disponibles

| Tipo | Descripción | Validaciones |
|------|-------------|--------------|
| `text` | Texto simple | min_length, max_length, regex |
| `textarea` | Texto largo | min_length, max_length |
| `number` | Número | min_value, max_value |
| `email` | Email | Formato email válido |
| `phone` | Teléfono | regex personalizado |
| `date` | Fecha | - |
| `datetime` | Fecha y hora | - |
| `select` | Lista desplegable | options requerido |
| `multiselect` | Selección múltiple | options requerido |
| `radio` | Radio buttons | options requerido |
| `checkbox` | Checkbox individual | - |
| `boolean` | Sí/No | - |
| `file` | Subir archivo | - |
| `scale` | Escala 1-10 | min_value, max_value |

## 🎨 Ejemplo de CSS

```css
.dynamic-form {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.field-group {
  margin-bottom: 20px;
}

.field-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.field-group input,
.field-group select,
.field-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: normal;
}

.scale-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.scale-group input[type="range"] {
  flex: 1;
}

.scale-value {
  min-width: 80px;
  text-align: center;
  background: #f0f0f0;
  padding: 4px 8px;
  border-radius: 4px;
}

.error-message {
  color: #e74c3c;
  font-size: 0.85em;
  margin-top: 5px;
}

.submit-btn {
  background: #3498db;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
}

.submit-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}
```

## 🧪 Testing

### Crear Formulario de Prueba

```bash
# En Django shell
python manage.py shell
```

```python
from dj_catalogs.infrastructure.catalogs.consultation import AppointmentType
from dj_appointments.infrastructure.models import DynamicForm, FormField

# Crear tipo de cita
appointment_type = AppointmentType.objects.create(name="Consulta General")

# Crear formulario
form = DynamicForm.objects.create(
    name="Evaluación Inicial",
    description="Formulario de evaluación inicial del paciente",
    appointment_type=appointment_type,
    is_active=True,
    order=1
)

# Crear campos
FormField.objects.create(
    form=form,
    field_name="edad",
    field_type="number",
    label="Edad",
    is_required=True,
    min_value=18,
    max_value=120,
    order=1
)

FormField.objects.create(
    form=form,
    field_name="sintomas",
    field_type="multiselect",
    label="Síntomas principales",
    is_required=True,
    options=[
        {"value": "dolor_cabeza", "label": "Dolor de cabeza"},
        {"value": "mareos", "label": "Mareos"},
        {"value": "nauseas", "label": "Náuseas"}
    ],
    order=2
)
```

## 🔍 Debugging

### Validar Respuestas

```python
from dj_appointments.application.utils.dynamic_forms import DynamicFormAPIGenerator

# Validar respuestas
responses = {
    "edad": 35,
    "sintomas": ["dolor_cabeza", "mareos"]
}

validated = DynamicFormAPIGenerator.validate_api_response(form, responses)
print(validated)
```

¡Listo! 🎉 El sistema de formularios dinámicos está completamente configurado y documentado para su uso con Angular.