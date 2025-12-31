'use client'

import { useState } from 'react'
import { useParams } from 'next/navigation'
import { useQuery, useMutation } from '@tanstack/react-query'
import { tenderApi, userApi } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import { TenderCard } from '@/components/TenderCard'
import { format } from 'date-fns'
import {
  Calendar,
  MapPin,
  Building2,
  IndianRupee,
  Clock,
  Tag,
  ExternalLink,
  Bookmark,
  BookmarkCheck,
  Sparkles,
  Loader2,
  AlertCircle,
  CheckCircle,
  XCircle,
  ArrowLeft,
} from 'lucide-react'
import Link from 'next/link'
import clsx from 'clsx'

export default function TenderDetailPage() {
  const params = useParams()
  const tenderId = Number(params.id)
  const { isAuthenticated } = useAuthStore()
  const [showAnalysis, setShowAnalysis] = useState(false)

  const { data: tender, isLoading, error } = useQuery({
    queryKey: ['tender', tenderId],
    queryFn: () => tenderApi.getById(tenderId),
  })

  const { data: similarTenders } = useQuery({
    queryKey: ['similar-tenders', tenderId],
    queryFn: () => tenderApi.getSimilar(tenderId, 5),
    enabled: !!tender,
  })

  const { data: analysis, isLoading: isAnalyzing } = useQuery({
    queryKey: ['tender-analysis', tenderId],
    queryFn: () => tenderApi.analyze(tenderId),
    enabled: showAnalysis,
  })

  const saveMutation = useMutation({
    mutationFn: () => userApi.saveOpportunity(tenderId),
  })

  const formatValue = (value: number) => {
    if (value >= 10000000) {
      return `₹${(value / 10000000).toFixed(2)} Crore`
    } else if (value >= 100000) {
      return `₹${(value / 100000).toFixed(2)} Lakh`
    }
    return `₹${value.toLocaleString('en-IN')}`
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Loader2 className="w-10 h-10 text-primary-600 animate-spin" />
      </div>
    )
  }

  if (error || !tender) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center">
        <AlertCircle className="w-12 h-12 text-red-500 mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Tender Not Found</h2>
        <p className="text-gray-600 mb-4">The tender you're looking for doesn't exist.</p>
        <Link href="/search" className="btn-primary">
          Back to Search
        </Link>
      </div>
    )
  }

  const deadline = tender.submission_deadline
    ? new Date(tender.submission_deadline)
    : null

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Link
            href="/search"
            className="inline-flex items-center text-sm text-gray-600 hover:text-gray-900 mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-1" />
            Back to Search
          </Link>

          <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
            <div className="flex-1">
              <h1 className="text-2xl md:text-3xl font-bold text-gray-900">
                {tender.title}
              </h1>
              {tender.organization && (
                <div className="flex items-center mt-2 text-gray-600">
                  <Building2 className="w-5 h-5 mr-2" />
                  <span>{tender.organization}</span>
                  {tender.department && (
                    <span className="text-gray-400 mx-2">•</span>
                  )}
                  {tender.department && <span>{tender.department}</span>}
                </div>
              )}
            </div>

            <div className="flex items-center space-x-3">
              {isAuthenticated && (
                <button
                  onClick={() => saveMutation.mutate()}
                  disabled={saveMutation.isPending}
                  className={clsx(
                    'flex items-center px-4 py-2 rounded-lg border transition-colors',
                    saveMutation.isSuccess
                      ? 'bg-green-50 border-green-200 text-green-700'
                      : 'border-gray-300 hover:bg-gray-50'
                  )}
                >
                  {saveMutation.isSuccess ? (
                    <>
                      <BookmarkCheck className="w-5 h-5 mr-2" />
                      Saved
                    </>
                  ) : (
                    <>
                      <Bookmark className="w-5 h-5 mr-2" />
                      Save
                    </>
                  )}
                </button>
              )}
              {tender.source_url && (
                <a
                  href={tender.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center px-4 py-2 rounded-lg bg-primary-600 text-white hover:bg-primary-700 transition-colors"
                >
                  <ExternalLink className="w-5 h-5 mr-2" />
                  View Original
                </a>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Key Details Card */}
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                Key Details
              </h2>
              <div className="grid sm:grid-cols-2 gap-4">
                {tender.estimated_value && (
                  <div className="flex items-start">
                    <IndianRupee className="w-5 h-5 text-green-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">Estimated Value</div>
                      <div className="font-semibold text-gray-900">
                        {formatValue(tender.estimated_value)}
                      </div>
                    </div>
                  </div>
                )}

                {deadline && (
                  <div className="flex items-start">
                    <Calendar className="w-5 h-5 text-blue-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">Submission Deadline</div>
                      <div className="font-semibold text-gray-900">
                        {format(deadline, 'dd MMMM yyyy')}
                      </div>
                    </div>
                  </div>
                )}

                {tender.state && (
                  <div className="flex items-start">
                    <MapPin className="w-5 h-5 text-red-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">Location</div>
                      <div className="font-semibold text-gray-900">
                        {tender.location || tender.state}
                      </div>
                    </div>
                  </div>
                )}

                {tender.nic_code && (
                  <div className="flex items-start">
                    <Tag className="w-5 h-5 text-purple-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">NIC Code</div>
                      <div className="font-semibold text-gray-900">
                        {tender.nic_code}
                      </div>
                    </div>
                  </div>
                )}

                {tender.emd_amount && (
                  <div className="flex items-start">
                    <IndianRupee className="w-5 h-5 text-yellow-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">EMD Amount</div>
                      <div className="font-semibold text-gray-900">
                        {formatValue(tender.emd_amount)}
                      </div>
                    </div>
                  </div>
                )}

                {tender.tender_fee && (
                  <div className="flex items-start">
                    <IndianRupee className="w-5 h-5 text-gray-600 mr-3 mt-0.5" />
                    <div>
                      <div className="text-sm text-gray-500">Tender Fee</div>
                      <div className="font-semibold text-gray-900">
                        {formatValue(tender.tender_fee)}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Description */}
            {tender.description && (
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">
                  Description
                </h2>
                <p className="text-gray-700 whitespace-pre-wrap">
                  {tender.description}
                </p>
              </div>
            )}

            {/* Eligibility */}
            {tender.eligibility_criteria && (
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">
                  Eligibility Criteria
                </h2>
                <p className="text-gray-700 whitespace-pre-wrap">
                  {tender.eligibility_criteria}
                </p>
              </div>
            )}

            {/* AI Analysis Section */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                  <Sparkles className="w-5 h-5 text-primary-600 mr-2" />
                  AI Analysis
                </h2>
                {!showAnalysis && (
                  <button
                    onClick={() => setShowAnalysis(true)}
                    className="btn-primary text-sm"
                  >
                    Analyze Opportunity
                  </button>
                )}
              </div>

              {isAnalyzing && (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="w-8 h-8 text-primary-600 animate-spin mr-3" />
                  <span className="text-gray-600">Analyzing opportunity...</span>
                </div>
              )}

              {analysis && (
                <div className="space-y-6">
                  {/* Summary */}
                  <div>
                    <h3 className="font-medium text-gray-900 mb-2">Summary</h3>
                    <p className="text-gray-700">{analysis.summary}</p>
                  </div>

                  {/* Key Requirements */}
                  {analysis.key_requirements.length > 0 && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">
                        Key Requirements
                      </h3>
                      <ul className="space-y-2">
                        {analysis.key_requirements.map((req, idx) => (
                          <li key={idx} className="flex items-start">
                            <CheckCircle className="w-5 h-5 text-green-500 mr-2 flex-shrink-0 mt-0.5" />
                            <span className="text-gray-700">{req}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Eligibility Analysis */}
                  <div>
                    <h3 className="font-medium text-gray-900 mb-2">
                      Eligibility Analysis
                    </h3>
                    <p className="text-gray-700">{analysis.eligibility_analysis}</p>
                  </div>

                  {/* Recommended Actions */}
                  {analysis.recommended_actions.length > 0 && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">
                        Recommended Actions
                      </h3>
                      <ul className="space-y-2">
                        {analysis.recommended_actions.map((action, idx) => (
                          <li key={idx} className="flex items-start">
                            <span className="w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center text-sm font-medium mr-2 flex-shrink-0">
                              {idx + 1}
                            </span>
                            <span className="text-gray-700">{action}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Risks */}
                  {analysis.risks.length > 0 && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">
                        Potential Risks
                      </h3>
                      <ul className="space-y-2">
                        {analysis.risks.map((risk, idx) => (
                          <li key={idx} className="flex items-start">
                            <XCircle className="w-5 h-5 text-red-500 mr-2 flex-shrink-0 mt-0.5" />
                            <span className="text-gray-700">{risk}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Match Assessment */}
                  {analysis.match_assessment && (
                    <div className="p-4 bg-blue-50 rounded-lg border border-blue-100">
                      <h3 className="font-medium text-blue-900 mb-2">
                        Match Assessment
                      </h3>
                      <p className="text-blue-800">{analysis.match_assessment}</p>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Status Card */}
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-3">Status</h3>
              <span
                className={clsx(
                  'badge',
                  tender.status === 'active'
                    ? 'bg-green-100 text-green-800'
                    : 'bg-gray-100 text-gray-800'
                )}
              >
                {tender.status.charAt(0).toUpperCase() + tender.status.slice(1)}
              </span>

              {tender.source && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="text-sm text-gray-500">Source</div>
                  <div className="font-medium text-gray-900 capitalize">
                    {tender.source.replace('_', ' ')}
                  </div>
                </div>
              )}

              {tender.publish_date && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="text-sm text-gray-500">Published</div>
                  <div className="font-medium text-gray-900">
                    {format(new Date(tender.publish_date), 'dd MMM yyyy')}
                  </div>
                </div>
              )}
            </div>

            {/* Similar Tenders */}
            {similarTenders && similarTenders.length > 0 && (
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-4">
                  Similar Opportunities
                </h3>
                <div className="space-y-3">
                  {similarTenders.map((similar) => (
                    <Link
                      key={similar.id}
                      href={`/tenders/${similar.id}`}
                      className="block p-3 rounded-lg border border-gray-100 hover:border-primary-200 hover:bg-primary-50 transition-colors"
                    >
                      <h4 className="font-medium text-gray-900 text-sm line-clamp-2">
                        {similar.title}
                      </h4>
                      {similar.match_score && (
                        <span className="text-xs text-primary-600 mt-1 inline-block">
                          {Math.round(similar.match_score * 100)}% similar
                        </span>
                      )}
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
