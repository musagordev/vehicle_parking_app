<script setup>
  import { ref, onMounted } from 'vue'
  import { authStore } from '@/stores/auth'
  import UserPieChart from '@/components/UserPieChart.vue'

  const users = ref([])
  const now = ref(new Date())
  const errorMessage = ref(null)
  const successMessage = ref(null)
  const authUserStore = authStore()
  const openUserView = ref(false)
  const viewUser = ref(null)
  const reservations = ref([])
  const parkingLots = ref([])

  const isLoading = ref(true)

  const fetchUsers = async () => {
    try{
        const response = await fetch('http://localhost:5000/api/get_users',{
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data = await response.json()

        if (!response.ok){
            throw new Error(data.message || "Error while fetching users!")
        }

        users.value = data.filter(user => user.roles_id==0)
    }catch(e){
        errorMessage.value=e.message
    }finally{
        isLoading.value = false
    }
  }

  const fetchReservations = async (userid) => {
    try{
        const response = await fetch(`http://localhost:5000/api/user_reservations/${userid}`, {
            method:'GET',
            headers:{'Authorization':`Bearer ${authUserStore.token}`}
        })

        const data= await response.json()
        
        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }
        reservations.value = data

    }catch(e){
        errorMessage.value=e.message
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
    }
  }

  const viewUserModal = (user) => {
    viewUser.value=user
    fetchReservations(viewUser.value.id)
    fetchParkingLots()
    openUserView.value = true
  }

  const closeModal = () => {
    openUserView.value = false
    reservations.value=[]
    errorMessage.value=''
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

  const findLotAndSpot = (reservation) => {
    for (const lot of parkingLots.value){
        const spot = lot.parkingspots.find(s => s.parking_spot_id == reservation.spot_id);

        if (spot){
            return {lot:lot, spot:spot}
        }
    }
  }

  onMounted(()=>{
    fetchUsers()
  })
  
</script>

<template>
    <div class="container my-5">
        <div v-if="isLoading">Yükleniyor... <i class="bi bi-hourglass-split"></i> </div>
        <div v-else-if="errorMessage && !openUserView">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> Registered Users </h1>
        </div>
        <div v-if="users.length > 0" class="table-responsive">
            <table class="table table-bordered table-hover table-striped">
                <thead class="table-success">
                    <tr>
                        <th>ID</th>
                        <th>Username</th>
                        <th>Full Name</th>
                        <th>e-mail</th>
                        <th>Address</th>
                        <th>City</th>
                        <th>Pin Code</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="user in users">
                        <td>#{{user.id}}</td>
                        <td><button style="color: inherit;" class="btn btn-link p-0" @click="viewUserModal(user)">{{user.username}}</button></td>
                        <td>{{user.full_name}}</td>
                        <td>{{user.email}}</td>
                        <td>{{user.address}}</td>
                        <td>{{user.user_city}}</td>
                        <td>{{user.pin_code}}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        <div v-else-if="!isLoading">
            <p class="alert alert-danger"> <b>There is no registered users!</b> </p>
        </div>
        <div v-if="openUserView" class="modal-overlay">
            <div class="modal-content bg-light">
                <div class="modal-header" style="background-color:beige">
                    <h4> Information of User: <b>@{{viewUser.username}}</b></h4>
                    <button class="close-btn" @click="closeModal">×</button>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="bg-dark text-white mx-auto p-4" style="border-radius: 1rem;">
                        <div class="row border-bottom py-2">
                            <div class="col">User ID: </div>
                            <div class="col"> #{{viewUser.id}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">Username: </div>
                            <div class="col"> #{{viewUser.username}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">Full Name: </div>
                            <div class="col"> {{viewUser.full_name}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">E-mail: </div>
                            <div class="col"> {{viewUser.email}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">Address: </div>
                            <div class="col"> {{viewUser.address}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">City: </div>
                            <div class="col"> {{viewUser.user_city}}</div>
                        </div>
                        <div class="row border-bottom py-2">
                            <div class="col">Pin Code: </div>
                            <div class="col"> {{viewUser.pin_code}}</div>
                        </div>
                    </div>
                    </div>
                    <div class="col-md-6">
                        <UserPieChart :reservations="reservations" :parkingLots="parkingLots" />
                    </div>
                </div>
                <div v-if="reservations.length > 0" class="table-responsive mt-3">
                    <table class="table table-bordered table-striped table-hover">
                        <caption style="caption-side:top; text-align:center; color:red;"><h3>Reservation History</h3></caption>
                        <thead>
                            <tr>
                                <td title="Reservation ID">Res. ID</td>
                                <td>Location ID</td>
                                <td>Location Name</td>
                                <td>Vehicle No</td>
                                <td>Spot Number</td>
                                <td>Booking Time</td>
                                <td>Leaving Time</td>
                                <td>Total Parking Fee</td>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="reservation in reservations">
                                <td>#{{ reservation.reserve_id }}</td>
                                <td>#{{findLotAndSpot(reservation).lot.parking_lot_id}}</td>
                                <td>{{findLotAndSpot(reservation).lot.prime_location_name}}</td>
                                <td>{{ reservation.vehicle_no }}</td>
                                <td>#{{ findLotAndSpot(reservation).spot.spot_number }}</td>
                                <td>{{ formatDate(reservation.parking_timestamp) }}</td>
                                <td v-if="reservation.leaving_timestamp">{{ formatDate(reservation.leaving_timestamp) }}</td>
                                <td v-else>Currently Occupied</td>
                                <td v-if="reservation.total_fee">${{reservation.total_fee}}.00</td>
                                <td v-else>${{ totalPrice(reservation) }}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                <p v-else class="alert alert-danger mt-3"> This user never booked a parking lot before!</p>
            </div>
        </div>
        <RouterLink to="/admin-dashboard" class="ml-2 mb-2 btn btn-secondary btn-secondary-custom"><i class="bi bi-arrow-left-circle"></i> Back to Dashboard</RouterLink>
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
        max-width: 1100px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        max-height: 90vh;
    }
</style>