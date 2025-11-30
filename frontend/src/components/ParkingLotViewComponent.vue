<script setup>
    import { ref } from 'vue'
    import { authStore } from '@/stores/auth'
    import ParkingLotComponent from '@/components/ParkingLotComponent.vue'
    import ParkingSpotViewComponent from '@/components/ParkingSpotViewComponent.vue'
    import LotPieChart from '@/components/LotPieChart.vue'

    const props = defineProps(['parkingLot', 'reservationList'])
    const emit = defineEmits(['lot-updated'])

    const now = ref(new Date())
    const openViewSpot = ref(false)
    const viewSpot = ref(null)
    const viewReservation= ref(null)
    const authUserStore = authStore()
    const errorMessage = ref(null)
    const successMessage = ref(null)
    const editLot = ref(false)


    const lotname = ref('')
    const price = ref('')
    const address = ref('')
    const l_city = ref('')
    const p_code = ref('')
    const max_spots = ref('')

    

    const currentLotId = props.parkingLot.parking_lot_id
    

    const openEditModal = async () => {
        editLot.value = true

        lotname.value = props.parkingLot.prime_location_name
        price.value = props.parkingLot.price
        address.value = props.parkingLot.address
        l_city.value = props.parkingLot.lot_city
        p_code.value = props.parkingLot.pin_code
        max_spots.value = props.parkingLot.max_num_of_spots

    }

    const closeModal = () => {
        editLot.value=false
        lotname.value = ''
        price.value = ''
        address.value = ''
        l_city.value = ''
        p_code.value = ''
        max_spots.value = ''
    }

    const editParkingLot = async () => {
        try{
            const response = await fetch(`http://localhost:5000/api/parkinglots/${currentLotId}`, {
            method:'PUT',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`
            },
            body: JSON.stringify({lotname: lotname.value, price: price.value, address: address.value, l_city:l_city.value, p_code: p_code.value, max_spots:max_spots.value })
            })

            errorMessage.value=''
            successMessage.value=''

            const data =await response.json()

            if(!response.ok){
                throw new Error(data.message || "Error while editing!")
            }

            successMessage.value=data.message    

            closeModal()
            emit('lot-updated')
            //await fetchParkingLots()  

        }catch(e){
            errorMessage.value=e.message
        }
    }

    const deleteParkingLot = async () => {
        try{
            const response = await fetch(`http://localhost:5000/api/parkinglots/${currentLotId}`, {
            method:'DELETE',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`}
            })
            errorMessage.value=''
            successMessage.value=''

            const data =await response.json()

            if(!response.ok){
                throw new Error(data.message || "Error while deleting!")
            }
            
            successMessage.value=data.message
            emit('lot-updated')
            //await fetchParkingLots()
        }catch(e){
            errorMessage.value=e.message
        }
    }

        const increaseParkingSpot = async () => {
        try{
            const response = await fetch(`http://localhost:5000/api/increase_parking_spot/${currentLotId}`, {
            method:'PUT',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`
            }
            })
            errorMessage.value=''
            successMessage.value=''

            const data =await response.json()

            if(!response.ok){
                throw new Error(data.message || "Error while increasing spot!")
            }

            successMessage.value = data.message
            emit('lot-updated')
            //await fetchParkingLots()

        }catch(e){
            errorMessage.value=e.message
        }
    }

        const decreaseParkingSpot = async () => {
        try{
            const response = await fetch(`http://localhost:5000/api/decrease_parking_spot/${currentLotId}`, {
            method:'PUT',
            headers:{
                'Content-Type':'application/json',
                'Authorization':`Bearer ${authUserStore.token}`
            }
            })
            errorMessage.value=''
            successMessage.value=''

            const data =await response.json()

            if(!response.ok){
                throw new Error(data.message || "Error while decreasing spot!")
            }
            successMessage.value=data.message
            emit('lot-updated')
            //await fetchParkingLots()

        }catch(e){
            errorMessage.value=e.message
        }
    }

    const viewSpotDetail = (spotAndLot) => {
        viewSpot.value = spotAndLot.spot
        const activeRes = props.reservationList?.find(res => 
            res.spot_id === spotAndLot.spot.parking_spot_id && 
            res.leaving_timestamp === null
        )

        viewReservation.value = activeRes || null        
        openViewSpot.value = true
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
</script>

<template>
    <div id="divid" class="d-flex justify-content-center text-center">
        <h1> {{parkingLot.prime_location_name}}</h1>
    </div>
    <div v-if="errorMessage">
        <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
    </div>
    <div v-else-if="successMessage">
        <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
    </div>
    <div class="row">
        <div class="col-md-4">
            <div class="bg-dark text-white mx-auto p-4" style="border-radius: 1rem;">
                <div class="row border-bottom py-2">
                    <div class="col">Location ID: </div>
                    <div class="col"> #{{parkingLot.parking_lot_id}}</div>
                </div>
                <div class="row border-bottom py-2">
                        <div class="col">Location Name: </div>
                        <div class="col"> {{parkingLot.prime_location_name}}</div>
                </div>
                <div class="row border-bottom py-2">
                        <div class="col">Address: </div>
                        <div class="col"> {{parkingLot.address}}</div>
                </div>
                <div class="row border-bottom py-2">
                        <div class="col">City: </div>
                        <div class="col"> {{parkingLot.lot_city}}</div>
                </div>
                <div class="row border-bottom py-2">
                        <div class="col">Pin Code: </div>
                        <div class="col"> {{parkingLot.pin_code}}</div>
                </div>
                <div class="row border-bottom py-2">
                        <div class="col">Price: </div>
                        <div class="col"> {{parkingLot.price}}</div>
                </div>
                <div class="row py-2">
                        <div class="col">Max. No of Spots: </div>
                        <div class="col"> {{parkingLot.max_num_of_spots}}</div>
                </div>
            </div>
        </div>
        <div class="col-md-4">
            <div class="d-flex" v-if="parkingLot.is_active">
                <ParkingLotComponent :parkingLot="parkingLot" @edit-lot="openEditModal" @view-spot="viewSpotDetail" @delete-lot="deleteParkingLot" @increase-spot="increaseParkingSpot" @decrease-spot="decreaseParkingSpot"></ParkingLotComponent>
            </div>
            <div class="d-flex" v-else>
                <p class="alert alert-danger" style="text-align:center">This Parking Location is not Active!</p>
            </div>
        </div>
        <div class="col-md-4" v-if="parkingLot.is_active">
            <LotPieChart :parkingLot="parkingLot" />
        </div>
    </div>
    <div v-if="editLot" class="modal-overlay">
        <div class="modal-content bg-light">
            <div class="modal-header">
                <h3>Edit Parking Lot</h3>
                <button class="close-btn" @click="closeModal">×</button>
            </div>
            <form id="create-lot-form" @submit.prevent=editParkingLot>
                <div class="row form-group">
                    <label class="col-5">Parking Lot Name</label>
                    <input type="text" id="lotname" class="col-7 form-control" v-model="lotname" required>
                </div>
                <div class="row form-group">
                    <label class="col-5">Price</label>
                    <input type="number" id="price" class="col-7 form-control" v-model="price" required>
                </div>
                <div class="row form-group">
                    <label class="col-5">Address</label>
                    <textarea rows="2" type="text" size="text" id="address" class="col-7 form-control" v-model="address" required></textarea>
                </div>
                <div class="row form-group">
                    <label class="col-5">City</label>
                    <input type="text" id="l_city" class="col-7 form-control" v-model="l_city" required>
                </div>
                <div class="row form-group">
                    <label class="col-5">Pin Code</label>
                    <input type="p_code" id="p_code" class="col-7 form-control" v-model="p_code" required>
                </div>
                <div class="row form-group">
                    <label class="col-5">Maximum Number Of Spots</label>
                    <input type="number" id="max_spots" class="col-7 form-control" v-model="max_spots" required>
                </div>                    
                <div form="create-lot-form" class="modal-footer">
                    <button class="btn btn-block btn-secondary btn-secondary-custom" type="submit">Edit</button>
                </div>
            </form>
        </div>
    </div>
    <div v-if="openViewSpot" class="modal-overlay">
        <ParkingSpotViewComponent :parkingSpot="viewSpot" :reservation="viewReservation" :parkingLot="parkingLot" @closeViewSpot="openViewSpot=false"></ParkingSpotViewComponent>
    </div>
    <div class="table-responsive mt-5">
        <table v-if="reservationList.length > 0" class="table table-bordered table-striped table-hover">
            <caption style="caption-side:top; text-align:center; color:red;"><h3>Reservation History</h3></caption>
            <thead>
                <tr>
                    <td>Reservation ID</td>
                    <td>Customer ID</td>
                    <td>Customer Username</td>
                    <td>Vehicle No</td>
                    <td>Spot No</td>
                    <td>Booking Time</td>
                    <td>Leaving Time</td>
                    <td>Total Parking Fee</td>
                </tr>
            </thead>
            <tbody>
                <tr v-for="reservation in reservationList">
                    <td>#{{ reservation.reserve_id }}</td>
                    <td>#{{ reservation.user_id }}</td>
                    <td>{{ reservation.username }}</td>
                    <td>{{ reservation.vehicle_no }}</td>
                    <td>{{ reservation.spot_no }}</td>
                    <td>{{ formatDate(reservation.parking_timestamp) }}</td>
                    <td v-if="reservation.leaving_timestamp">{{ formatDate(reservation.leaving_timestamp) }}</td>
                    <td v-else style="color:red">Currently Occupied!</td>
                    <td v-if="reservation.total_fee">${{ reservation.total_fee }}.00</td>
                    <td v-else> ${{totalPrice(reservation)}}</td>
                </tr>
            </tbody>
        </table>   
        <p v-else class="alert alert-danger">This parking lot has no reservation in history</p>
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