<script setup>
    import {ref} from 'vue'
    const props = defineProps(['parkingSpot', 'parkingLot', 'reservation'])

    const emit = defineEmits(['closeViewSpot'])

    const now = ref(new Date())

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
    <div class="modal-content bg-light">
        <div class="modal-header">
            <h4> Details of Parking Spot: <b>#{{parkingSpot.spot_number}} of {{parkingLot.prime_location_name}}</b></h4>
            <button class="close-btn" @click="emit('closeViewSpot')">×</button>
        </div>
        <div class="row border-bottom py-2">
            <div class="col">Prime Location Name: </div>
            <div class="col"> {{parkingLot.prime_location_name}}</div>
        </div>
        <div class="row border-bottom py-2">
            <div class="col">Spot ID: </div>
            <div class="col"> #{{parkingSpot.parking_spot_id}}</div>
        </div>
        <div class="row border-bottom py-2">
            <div class="col">Spot Number: </div>
            <div class="col"> #{{parkingSpot.spot_number}}</div>
        </div>
        <div class="row border-bottom py-2">
            <div class="col">Price per hour: </div>
            <div class="col"> ${{parkingLot.price}}</div>
        </div>
        <div class="row border-bottom py-2">
            <div class="col">Status of Spot: </div>
            <div class="col" v-if="parkingSpot.status_code=='A'" style="color:green">(A) Available</div>
            <div class="col" v-if="parkingSpot.status_code=='O'" style="color:red">(O) Occupied</div>
        </div>
        <div v-if="parkingSpot.status_code=='O' && reservation" class="row border-bottom py-2">
            <div class="col">Customer ID: </div>
            <div class="col"> #{{ reservation.user_id }}</div>
        </div>
        <div v-if="parkingSpot.status_code=='O' && reservation" class="row border-bottom py-2">
            <div class="col">Vehicle Number: </div>
            <div class="col">{{ reservation.vehicle_no }}</div>
        </div>
        <div v-if="parkingSpot.status_code=='O' && reservation" class="row border-bottom py-2">
            <div class="col">Booking Time: </div>
            <div class="col"> {{formatDate( reservation.parking_timestamp )}}</div>
        </div>
        <div v-if="parkingSpot.status_code=='O' && reservation" class="row border-bottom py-2">
            <div class="col">Estimated Cost: </div>
            <div class="col"> ${{totalPrice(reservation)}}</div>
        </div>
    </div>
</template>

<style scoped>
    .close-btn {
        background: none;
        border: none;
        font-size: 1.5rem;
        cursor: pointer;
    }
</style>