# API Flow

## Start research pipeline

```http
POST /api/v1/research
Content-Type: application/json

{
  "topic": "Quantum Computing",
  "mode": "academic",
  "theme": "modern"
}
```

**Response:** `{ "job_id", "status": "pending", "presentation_id" }`

## Poll job status

```http
GET /api/v1/jobs/{job_id}
```

**Response:** `{ "status", "current_step", "progress", "message", "presentation_id" }`

## Get presentation

```http
GET /api/v1/presentations/{id}
```

Returns slides, sources, speaker notes metadata, review summary.

## Export

```http
GET /api/v1/presentations/{id}/export/pptx
GET /api/v1/presentations/{id}/export/pdf
```

## Voice practice (Release 5)

```http
POST /api/v1/voice/analyze
{ "transcript": "...", "slide_count": 8 }
```

## Collaboration state

```http
GET /api/v1/collaboration/{presentation_id}/state
```
