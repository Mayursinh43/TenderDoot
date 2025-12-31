'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import { userApi } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { Bookmark, Loader2, FileQuestion } from 'lucide-react'
import Link from 'next/link'

export default function SavedPage() {
  const router = useRouter()
  const { isAuthenticated } = useAuthStore()

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, router])

  const { data: savedItems, isLoading } = useQuery({
    queryKey: ['saved-opportunities'],
    queryFn: userApi.getSavedOpportunities,
    enabled: isAuthenticated,
  })

  if (!isAuthenticated) {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-100 py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center">
            <Bookmark className="w-6 h-6 mr-2 text-primary-600" />
            Saved Opportunities
          </h1>
          <p className="mt-1 text-gray-600">
            Track and manage your saved tender opportunities
          </p>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-10 h-10 text-primary-600 animate-spin" />
          </div>
        ) : !savedItems || savedItems.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20">
            <FileQuestion className="w-16 h-16 text-gray-300 mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              No Saved Opportunities
            </h3>
            <p className="text-gray-600 text-center max-w-md mb-6">
              You haven't saved any tender opportunities yet. Browse tenders and
              save the ones that interest you.
            </p>
            <Link href="/search" className="btn-primary">
              Search Tenders
            </Link>
          </div>
        ) : (
          <div className="grid gap-4">
            {savedItems.map((item: any) => (
              <Link
                key={item.id}
                href={`/tenders/${item.tender_id}`}
                className="card hover:shadow-lg transition-shadow"
              >
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-semibold text-gray-900">
                      Tender #{item.tender_id}
                    </h3>
                    {item.notes && (
                      <p className="text-sm text-gray-600 mt-1">{item.notes}</p>
                    )}
                    <div className="flex items-center mt-2 space-x-4 text-sm text-gray-500">
                      <span>Saved on {new Date(item.created_at).toLocaleDateString()}</span>
                      {item.match_score && (
                        <span className="text-primary-600 font-medium">
                          {Math.round(item.match_score * 100)}% Match
                        </span>
                      )}
                    </div>
                  </div>
                  <span
                    className={`badge ${
                      item.status === 'saved'
                        ? 'bg-blue-100 text-blue-800'
                        : item.status === 'applied'
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {item.status}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
