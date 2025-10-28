"use client"

import { useState } from "react"
import Image from "next/image"
import Link from "next/link"
import { ArrowLeft, ShoppingCart, Heart } from "lucide-react"
import { plants } from "@/lib/plants-data"

export default function PlantDetails({ params }: { params: { id: string } }) {
  const plant = plants.find((p) => p.id === params.id)
  const [quantity, setQuantity] = useState(1)
  const [isWishlisted, setIsWishlisted] = useState(false)

  if (!plant) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Plant not found</h1>
          <Link href="/" className="text-primary hover:underline">
            Back to home
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-white border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center">
          <Link href="/" className="flex items-center gap-2 text-primary hover:text-accent transition">
            <ArrowLeft size={20} />
            <span>Back</span>
          </Link>
        </div>
      </header>

      {/* Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
          {/* Image */}
          <div className="flex items-center justify-center">
            <div className="relative w-full h-96 bg-muted rounded-lg overflow-hidden">
              <Image src={plant.image || "/placeholder.svg"} alt={plant.name} fill className="object-cover" />
            </div>
          </div>

          {/* Details */}
          <div className="flex flex-col justify-center">
            <h1 className="text-4xl font-bold text-foreground mb-2">{plant.name}</h1>
            <p className="text-muted-foreground mb-6">{plant.botanicalName}</p>

            {/* Rating */}
            <div className="flex items-center gap-2 mb-6">
              <div className="flex gap-1">
                {[...Array(5)].map((_, i) => (
                  <span key={i} className="text-accent">
                    ★
                  </span>
                ))}
              </div>
              <span className="text-muted-foreground">(128 reviews)</span>
            </div>

            {/* Price */}
            <div className="mb-8">
              <span className="text-4xl font-bold text-primary">₹{plant.price}</span>
            </div>

            {/* Description */}
            <p className="text-foreground mb-8 leading-relaxed">{plant.fullDescription}</p>

            {/* Benefits */}
            <div className="mb-8">
              <h3 className="font-bold text-lg mb-4">Benefits</h3>
              <ul className="space-y-2">
                {plant.benefits.map((benefit, idx) => (
                  <li key={idx} className="flex items-start gap-3">
                    <span className="text-accent mt-1">✓</span>
                    <span className="text-foreground">{benefit}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Quantity and Actions */}
            <div className="flex gap-4 mb-8">
              <div className="flex items-center border border-border rounded-lg">
                <button
                  onClick={() => setQuantity(Math.max(1, quantity - 1))}
                  className="px-4 py-2 text-foreground hover:bg-muted transition"
                >
                  −
                </button>
                <span className="px-6 py-2 font-semibold">{quantity}</span>
                <button
                  onClick={() => setQuantity(quantity + 1)}
                  className="px-4 py-2 text-foreground hover:bg-muted transition"
                >
                  +
                </button>
              </div>

              <button className="flex-1 bg-primary text-primary-foreground px-6 py-3 rounded-lg font-semibold hover:bg-accent transition flex items-center justify-center gap-2">
                <ShoppingCart size={20} />
                Confirm Purchase
              </button>

              <button
                onClick={() => setIsWishlisted(!isWishlisted)}
                className={`px-6 py-3 rounded-lg font-semibold transition ${
                  isWishlisted ? "bg-accent text-accent-foreground" : "bg-muted text-foreground hover:bg-border"
                }`}
              >
                <Heart size={20} fill={isWishlisted ? "currentColor" : "none"} />
              </button>
            </div>

            {/* Care Tips */}
            <div className="bg-secondary/20 p-6 rounded-lg">
              <h3 className="font-bold mb-3">Care Tips</h3>
              <ul className="text-sm text-foreground space-y-2">
                <li>• Water when soil is dry to touch</li>
                <li>• Place in indirect sunlight</li>
                <li>• Keep away from cold drafts</li>
                <li>• Mist leaves occasionally for humidity</li>
              </ul>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
