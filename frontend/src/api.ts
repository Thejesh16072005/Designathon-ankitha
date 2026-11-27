import axios from 'axios'
export const api=axios.create({baseURL:'/api/v1',timeout:15000})
api.interceptors.request.use((config)=>{config.headers['X-Correlation-ID']=config.headers['X-Correlation-ID']||crypto.randomUUID();return config})
api.interceptors.response.use((response)=>response,(error)=>{if(error.code==='ECONNABORTED'||error.response?.status>=500){error.message='Service temporarily unavailable. The system will retry safely.'}return Promise.reject(error)})
export const fetchDashboard=async()=> (await api.get('/dashboard')).data.data
export const startDemo=async()=> (await api.post('/demo/start')).data.data
export const fetchPlans=async()=> (await api.get('/recovery-plans')).data.data
export const approvePlan=async(planId:string,decision='approve',reason='Approved after operational and passenger impact review')=> (await api.post('/approvals',{plan_id:planId,decision,reason},{headers:{'Idempotency-Key':`${decision}-${planId}-${Date.now()}`}})).data.data
export const replan=async(disruptionId:string,condition:string)=> (await api.post('/replan',{disruption_id:disruptionId,condition})).data.data
export const fetchAnalytics=async()=> (await api.get('/analytics')).data.data
export const fetchWorkOrders=async()=> (await api.get('/work-orders')).data.data
export const fetchNotifications=async()=> (await api.get('/notifications?limit=250')).data.data
export const fetchFlights=async()=> (await api.get('/flights?limit=100')).data.data
export const fetchAssets=async()=> (await api.get('/assets')).data.data
export const fetchTraveler=async(passengerId:string)=> (await api.get(`/traveler/${passengerId}`)).data.data
export const updateWorkOrder=async(workOrderId:string,status:string)=> (await api.patch(`/work-orders/${workOrderId}`,{status})).data.data
export const updateCondition=async(disruptionId:string,condition:string,severity?:string)=> (await api.post('/conditions',{disruption_id:disruptionId,condition,severity})).data.data
export const fetchHistory=async(disruptionId:string)=> (await api.get(`/history/${disruptionId}`)).data.data
export const travelerAction=async(passengerId:string,action:string,flightNumber?:string)=> (await api.post('/traveler/action',{passenger_id:passengerId,action,flight_number:flightNumber})).data.data
export const fetchApprovals=async()=> (await api.get('/approvals')).data.data
export const fetchAudit=async()=> (await api.get('/audit')).data.data
export const fetchAgentStatus=async()=> (await api.get('/agents/status')).data.data
export const fetchSessionStatus=async()=> (await api.get('/session')).data.data
export const fetchTrains=async()=> (await api.get('/trains?limit=50')).data.data
export const fetchBookings=async()=> (await api.get('/bookings?limit=500')).data.data
export const fetchCrewDuty=async()=> (await api.get('/crew-duty?limit=100')).data.data
export const refreshWeather=async()=> (await api.post('/weather/refresh')).data.data
export const fetchAgentLogs=async()=> (await api.get('/agents/logs?limit=100')).data.data
