<script setup>
  import { ref, onMounted, onUnmounted } from 'vue'
  import { authStore } from '@/stores/auth'

  const now = ref(new Date())
  let timer = null

  const showReleaseModal = ref(false)
  const errorMessage = ref(null)
  const successMessage = ref(null)
  const isLoading = ref(true)
  const allReservations = ref([])
  const onGoingReservations = ref([])
  const completedReservations = ref([])
  const parkingLots = ref([])

  const selectedReservation = ref(null)
  const spot_id = ref(null)
  const reserve_id = ref(null)
  const spot_number = ref(null)
  const location = ref(null)
  const vehicle_no = ref(null)
  const booking_time = ref(null)
  const price = ref(null)
  const estimated_price = ref(null)


  const authUserStore = authStore()

  const findLotAndSpot = (reservation) => {
    for (const lot of parkingLots.value){
        const spot = lot.parkingspots.find(s => s.parking_spot_id == reservation.spot_id);

        if (spot){
            return {lot:lot, spot:spot}
        }
    }
  }


  const fetchParkingLots = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/parkinglots',{
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data= await response.json()
        
        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }
        
        parkingLots.value=data

    }catch(e){
        errorMessage.value=e.message;
    }finally{
        isLoading.value = false
    }
  }

  const fetchReservations = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/user_reservations', {
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data= await response.json()
        
        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }
        allReservations.value = data
        onGoingReservations.value = allReservations.value.filter(reservations => reservations.leaving_timestamp == null)
        completedReservations.value = allReservations.value.filter(reservations => reservations.leaving_timestamp != null)
    }catch(e){
        errorMessage.value=e.message
    }
  }

  const releaseReservation = async (reserveid) =>{
    try{
        const response = await fetch(`http://localhost:5000/api/release_reservation/${reserveid}`,{
            method:'POST',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`                
            }
        })

        errorMessage.value=''
        successMessage.value=''

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.message || "Error while increasing spot!")
        }

        await fetchParkingLots() 
        await fetchReservations()
        successMessage.value=data.message  
        
        closeReleaseModal()
    }catch(e){
        errorMessage.value=e.message
    }
  }

  const exportCSV = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/export_csv', {
            method: 'POST',
            headers: {'Authorization': `Bearer ${authUserStore.token}`}
        })

        const data = await response.json()
        errorMessage.value=''
        successMessage.value=''

        if (!response.ok) {
            throw new Error(data.message || "Error!")
        }

        successMessage.value=data.message 
    }catch(e){
        errorMessage.value = e.message
    }
  }

  const openReleaseModal = async (reservation) => {
    selectedReservation.value = reservation
    reserve_id.value = reservation.reserve_id
    spot_id.value = reservation.spot_id
    spot_number.value = findLotAndSpot(reservation).spot.spot_number
    location.value = findLotAndSpot(reservation).lot.prime_location_name
    vehicle_no.value = reservation.vehicle_no
    booking_time.value = reservation.parking_timestamp
    price.value = reservation.parking_cost
    estimated_price.value = totalPrice(reservation)
    showReleaseModal.value=true
  }

  const closeReleaseModal = () => {
    selectedReservation.value =''
    reserve_id.value = ''
    spot_number.value = ''
    location.value = ''
    vehicle_no.value = ''
    booking_time.value = ''
    price.value = ''
    estimated_price.value = ''
    showReleaseModal.value=false
  }

  const formatDate = (date) => {
    if (!date) {return '-'}
    const formattedDate = new Date(date)
    return formattedDate.toLocaleString('tr-TR')
  }

  const timePassedByHours = (reservation) => {
    const startTime = new Date(reservation.parking_timestamp)
    const currentTime = now.value.getTime();
    const timePassed = (currentTime-startTime)/(1000*60*60)
    return Math.ceil(timePassed)
  }

  const totalPrice = (reservation) => {
    const hours = timePassedByHours(reservation)
    const estPrice = reservation.parking_cost * hours
    return estPrice.toFixed(2)
  }

  onMounted(()=>{
    fetchParkingLots()
    fetchReservations()
    timer = setInterval(() => {
        now.value = new Date()
    }, 1000)
  })

  onUnmounted(()=>{
    if (timer) clearInterval(timer)
  })

</script>

<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> My Reservations </h1>
        </div>
        <div v-if="isLoading">Loading... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
        <button @click="exportCSV" class="btn btn-warning">
            <i class="bi bi-file-earmark-spreadsheet"></i> Export My History (CSV)
        </button>
        <div class="table-responsive" v-if="!isLoading">
            <table class="table table-bordered table-striped table-hover">
                <caption style="caption-side:top; text-align:center; color:red;"><h3>Ongoing Reservations</h3></caption>
                <thead v-if="onGoingReservations.length > 0">
                    <tr>
                        <th title="Reservation ID">Res. ID</th>
                        <th>Spot Number</th>
                        <th>Location</th>
                        <th>Vehicle No</th>
                        <th>Booking Time</th>
                        <th>Price</th>
                        <th title="Estimated Price">Est. Price</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="reservation in onGoingReservations">
                        <td>#{{ reservation.reserve_id }}</td>
                        <td># {{findLotAndSpot(reservation).spot.spot_number}}</td>
                        <td>{{findLotAndSpot(reservation).lot.prime_location_name}}</td>
                        <td>{{ reservation.vehicle_no }}</td>
                        <td>{{ formatDate(reservation.parking_timestamp) }}</td>
                        <td>${{ reservation.parking_cost }}(/per hour)</td>
                        <td>${{ totalPrice(reservation) }}</td>
                        <td><button class='btn btn-success btn-sm' @click="openReleaseModal(reservation)">Release!</button></td>
                    </tr>
                </tbody>
                <p class="alert alert-danger" v-if="onGoingReservations.length == 0"> <b>You do not have ongoing reservation!</b></p>
            </table>
            <table class="table table-bordered table-striped table-hover">
                <caption style="caption-side:top; text-align:center; color:red;"><h3>Completed Reservations</h3></caption>
                <thead v-if="completedReservations.length > 0">
                    <tr>
                        <th title="Reservation ID">Res. ID</th>
                        <th>Spot Number</th>
                        <th>Location</th>
                        <th>Vehicle No</th>
                        <th>Booking Time</th>
                        <th>Releasing Time</th>
                        <th>Total Cost</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="reservation in completedReservations">
                        <td>#{{ reservation.reserve_id }}</td>
                        <td>#{{findLotAndSpot(reservation).spot.spot_number}}</td>
                        <td>{{findLotAndSpot(reservation).lot.prime_location_name}}</td>
                        <td>{{ reservation.vehicle_no }}</td>
                        <td>{{ formatDate(reservation.parking_timestamp) }}</td>
                        <td>{{ formatDate(reservation.leaving_timestamp) }}</td>
                        <td>${{ reservation.total_fee }}</td>
                        <td><button class='btn btn-danger disabled btn-sm'>Parked Out!</button></td>
                    </tr>
                </tbody>
                <p class="alert alert-danger" v-if="completedReservations.length == 0"> <b>You do not have completed reservation!</b></p>
            </table>
        </div>
        <div v-if="showReleaseModal" class="modal-overlay">
            <div class="modal-content bg-light">
                <div class="modal-header">
                    <h3> You are reviewing details of a reservation at <b>#{{ reserve_id }}</b> Reservation on <b>{{ location }}</b> Spot Number #{{ spot_number}}</h3>
                    <button class="close-btn" @click="closeReleaseModal">×</button>
                </div>
                <form @submit.prevent="releaseReservation(reserve_id)">
                    <div class="row form-group">
                        <label class="col-5">Spot ID</label>
                        <input type="text" class="col-7 form-control" :value="'#'+spot_id" readonly />
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Spot Number</label>
                        <input type="text" class="col-7 form-control" :value="'#'+spot_number" readonly/>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Vehicle Number</label>
                        <input type="text" class="col-7 form-control" :value="vehicle_no" readonly/>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Booking Time</label>
                        <input type="text" class="col-7 form-control" :value="formatDate(booking_time)" readonly/>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Releasing Time</label>
                        <input type="text" class="col-7 form-control" :value="formatDate(now)" readonly/>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Total Parking Hours</label>
                        <input type="text" class="col-7 form-control" :value="timePassedByHours(selectedReservation)" readonly/>
                    </div>
                    <div class="row form-group">
                        <label class="col-5">Current Total Cost</label>
                        <input type="text" class="col-7 form-control" :value="totalPrice(selectedReservation)" readonly/>
                    </div>
                    <div class="modal-footer">
                        <button class="btn btn-block btn-secondary btn-secondary-custom" type="submit">Release</button>
                    </div>
                </form>
            </div> 
        </div>
    </div>
</template>

<style scoped>
    .modal-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.5);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 1000;
    }
    .modal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20px;
    }
    .modal-content {
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        width: 100%;
        max-width: 650px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }
    .modal-footer {
        display: flex;
        justify-content: flex-end;
    }
</style>