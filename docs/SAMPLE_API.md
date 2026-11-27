# Sample API

## Start Demo

Request: `POST /api/v1/demo/start`

Response includes `disruption`, `impact`, `plans`, `work_order`, `notifications`, and `status`.

## Login

`POST /api/v1/auth/login` with `{ "username":"controller", "password":"controller" }`

## Approve

`POST /api/v1/approvals` with `plan_id`, `decision`, and `reason`.
