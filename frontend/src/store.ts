import { configureStore, createSlice, PayloadAction } from '@reduxjs/toolkit'

interface AppState {scenarioStarted:boolean; selectedPlan:string|null; lastAction:string}
const initialState:AppState={scenarioStarted:false,selectedPlan:null,lastAction:'System ready'}
const appSlice=createSlice({name:'app',initialState,reducers:{startScenario(state){state.scenarioStarted=true;state.lastAction='Chennai storm scenario started'},selectPlan(state,action:PayloadAction<string>){state.selectedPlan=action.payload},setLastAction(state,action:PayloadAction<string>){state.lastAction=action.payload}}})
export const {startScenario,selectPlan,setLastAction}=appSlice.actions
export const store=configureStore({reducer:{app:appSlice.reducer}})
export type RootState=ReturnType<typeof store.getState>
export type AppDispatch=typeof store.dispatch
