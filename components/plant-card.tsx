"use client"

import { useState } from "react"
import Image from "next/image"
import Link from "next/link"
import { ShoppingCart } from "lucide-react"

interface Plant {
  id: string
  name: string
  price: number
  image: string
  description: string
}

export default function PlantCard({ plant }: { plant: Plant }) {
  const [isHovered, setIsHovered] = useState(false)

  return (
    <Link href={`/plant/${plant.id}`}>
      <div
        className="bg-card rounded-lg overflow-hidden shadow-sm hover:shadow-lg transition-all duration-300 cursor-pointer h-full flex flex-col"
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      >
        {/* Image Container */}
        <div className="relative w-full h-48 bg-muted overflow-hidden">
          <Image
            src={plant.image || "/placeholder.svg"}
            alt={plant.name}
            fill
            className={`object-cover transition-transform duration-300 ${isHovered ? "scale-110" : "scale-100"}`}
          />
          <div className="absolute inset-0 bg-black/0 hover:bg-black/10 transition-colors" />
        </div>

        {/* Content */}
        <div className="p-4 flex-1 flex flex-col">
          <h3 className="font-bold text-lg text-foreground mb-1">{plant.name}</h3>
          <p className="text-sm text-muted-foreground mb-4 flex-1">{plant.description}</p>

          {/* Price and Button */}
          <div className="flex justify-between items-center">
            <span className="text-2xl font-bold text-primary">₹{plant.price}</span>
            <button
              onClick={(e) => {
                e.preventDefault()
                e.stopPropagation()
              }}
              className="bg-accent text-accent-foreground p-2 rounded-lg hover:bg-primary transition"
            >
              <ShoppingCart size={20} />
            </button>
          </div>
        </div>
      </div>
    </Link>
  )
}
