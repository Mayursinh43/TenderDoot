'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { userApi, type BusinessProfile } from '@/lib/api'
import { useAuthStore } from '@/lib/store'
import {
  Building2,
  Save,
  Loader2,
  Sparkles,
  AlertCircle,
  CheckCircle,
} from 'lucide-react'
import clsx from 'clsx'

const profileSchema = z.object({
  company_name: z.string().min(1, 'Company name is required'),
  description: z.string().optional(),
  primary_nic_code: z.string().optional(),
  registration_number: z.string().optional(),
  gstin: z.string().optional(),
  pan: z.string().optional(),
  turnover_range: z.string().optional(),
  employee_count: z.number().optional(),
  year_established: z.number().optional(),
  capabilities: z.string().optional(),
  state: z.string().optional(),
  city: z.string().optional(),
})

type ProfileFormData = z.infer<typeof profileSchema>

const TURNOVER_RANGES = [
  'Below ₹1 Crore',
  '₹1-5 Crore',
  '₹5-10 Crore',
  '₹10-50 Crore',
  '₹50-100 Crore',
  '₹100-500 Crore',
  'Above ₹500 Crore',
]

const INDIAN_STATES = [
  'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
  'Delhi', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand',
  'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
  'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab', 'Rajasthan',
  'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh',
  'Uttarakhand', 'West Bengal',
]

export default function ProfilePage() {
  const router = useRouter()
  const queryClient = useQueryClient()
  const { isAuthenticated, user } = useAuthStore()
  const [nicSuggestions, setNicSuggestions] = useState<
    Array<{ code: string; description: string; relevance: string }>
  >([])

  // Redirect if not authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, router])

  const { data: profile, isLoading } = useQuery({
    queryKey: ['profile'],
    queryFn: userApi.getProfile,
    enabled: isAuthenticated,
  })

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isDirty },
  } = useForm<ProfileFormData>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      company_name: '',
      description: '',
      primary_nic_code: '',
      registration_number: '',
      gstin: '',
      pan: '',
      turnover_range: '',
      capabilities: '',
      state: '',
      city: '',
    },
  })

  // Update form when profile loads
  useEffect(() => {
    if (profile) {
      setValue('company_name', profile.company_name)
      setValue('description', profile.description || '')
      setValue('primary_nic_code', profile.primary_nic_code || '')
      setValue('registration_number', profile.registration_number || '')
      setValue('gstin', profile.gstin || '')
      setValue('pan', profile.pan || '')
      setValue('turnover_range', profile.turnover_range || '')
      setValue('employee_count', profile.employee_count || undefined)
      setValue('year_established', profile.year_established || undefined)
      setValue('capabilities', profile.capabilities || '')
      setValue('state', profile.state || '')
      setValue('city', profile.city || '')
    }
  }, [profile, setValue])

  const createMutation = useMutation({
    mutationFn: userApi.createProfile,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] })
    },
  })

  const updateMutation = useMutation({
    mutationFn: userApi.updateProfile,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] })
    },
  })

  const suggestNicMutation = useMutation({
    mutationFn: userApi.suggestNICCodes,
    onSuccess: (data) => {
      setNicSuggestions(data)
    },
  })

  const onSubmit = async (data: ProfileFormData) => {
    if (profile) {
      await updateMutation.mutateAsync(data)
    } else {
      await createMutation.mutateAsync(data as any)
    }
  }

  const isSubmitting = createMutation.isPending || updateMutation.isPending
  const isSuccess = createMutation.isSuccess || updateMutation.isSuccess

  if (!isAuthenticated) {
    return null
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Loader2 className="w-10 h-10 text-primary-600 animate-spin" />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Business Profile</h1>
          <p className="mt-1 text-gray-600">
            Your business profile helps us find relevant government tenders based on
            your industry and capabilities.
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Basic Information */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <Building2 className="w-5 h-5 mr-2 text-primary-600" />
              Basic Information
            </h2>

            <div className="grid gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Company Name *
                </label>
                <input
                  {...register('company_name')}
                  className={clsx(
                    'input-field',
                    errors.company_name && 'border-red-500'
                  )}
                  placeholder="Your company name"
                />
                {errors.company_name && (
                  <p className="text-sm text-red-600 mt-1">
                    {errors.company_name.message}
                  </p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Business Description
                </label>
                <textarea
                  {...register('description')}
                  rows={4}
                  className="input-field"
                  placeholder="Describe what your company does, your specializations, and key services..."
                />
              </div>

              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    State
                  </label>
                  <select {...register('state')} className="input-field">
                    <option value="">Select State</option>
                    {INDIAN_STATES.map((state) => (
                      <option key={state} value={state}>
                        {state}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    City
                  </label>
                  <input
                    {...register('city')}
                    className="input-field"
                    placeholder="City"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* NIC Code */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Industry Classification (NIC Code)
            </h2>
            <p className="text-sm text-gray-600 mb-4">
              The National Industrial Classification (NIC) code helps match your
              business with relevant government tenders.
            </p>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Primary NIC Code
                </label>
                <input
                  {...register('primary_nic_code')}
                  className="input-field"
                  placeholder="e.g., 6201 for Computer programming"
                />
              </div>

              {profile && (
                <button
                  type="button"
                  onClick={() => suggestNicMutation.mutate()}
                  disabled={suggestNicMutation.isPending}
                  className="flex items-center text-sm text-primary-600 hover:text-primary-700"
                >
                  {suggestNicMutation.isPending ? (
                    <Loader2 className="w-4 h-4 mr-1 animate-spin" />
                  ) : (
                    <Sparkles className="w-4 h-4 mr-1" />
                  )}
                  Suggest NIC codes based on my profile
                </button>
              )}

              {nicSuggestions.length > 0 && (
                <div className="mt-4 space-y-2">
                  <p className="text-sm font-medium text-gray-700">Suggested NIC Codes:</p>
                  {nicSuggestions.map((suggestion) => (
                    <button
                      key={suggestion.code}
                      type="button"
                      onClick={() => setValue('primary_nic_code', suggestion.code)}
                      className="w-full text-left p-3 rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50 transition-colors"
                    >
                      <div className="font-medium text-gray-900">
                        {suggestion.code} - {suggestion.description}
                      </div>
                      <div className="text-sm text-gray-600 mt-1">
                        {suggestion.relevance}
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Registration Details */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Registration Details
            </h2>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Registration Number
                </label>
                <input
                  {...register('registration_number')}
                  className="input-field"
                  placeholder="Company registration number"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  GSTIN
                </label>
                <input
                  {...register('gstin')}
                  className="input-field"
                  placeholder="GST Identification Number"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  PAN
                </label>
                <input
                  {...register('pan')}
                  className="input-field"
                  placeholder="Permanent Account Number"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Annual Turnover
                </label>
                <select {...register('turnover_range')} className="input-field">
                  <option value="">Select Range</option>
                  {TURNOVER_RANGES.map((range) => (
                    <option key={range} value={range}>
                      {range}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Employee Count
                </label>
                <input
                  type="number"
                  {...register('employee_count', { valueAsNumber: true })}
                  className="input-field"
                  placeholder="Number of employees"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Year Established
                </label>
                <input
                  type="number"
                  {...register('year_established', { valueAsNumber: true })}
                  className="input-field"
                  placeholder="e.g., 2010"
                />
              </div>
            </div>
          </div>

          {/* Capabilities */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Capabilities & Expertise
            </h2>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Key Capabilities
              </label>
              <textarea
                {...register('capabilities')}
                rows={4}
                className="input-field"
                placeholder="Describe your core competencies, technical capabilities, past experience with government projects, certifications, etc."
              />
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex items-center justify-between">
            <div>
              {isSuccess && (
                <span className="flex items-center text-green-600">
                  <CheckCircle className="w-5 h-5 mr-1" />
                  Profile saved successfully
                </span>
              )}
              {(createMutation.isError || updateMutation.isError) && (
                <span className="flex items-center text-red-600">
                  <AlertCircle className="w-5 h-5 mr-1" />
                  Failed to save profile
                </span>
              )}
            </div>
            <button
              type="submit"
              disabled={isSubmitting || !isDirty}
              className={clsx(
                'btn-primary flex items-center',
                (isSubmitting || !isDirty) && 'opacity-50 cursor-not-allowed'
              )}
            >
              {isSubmitting ? (
                <Loader2 className="w-5 h-5 mr-2 animate-spin" />
              ) : (
                <Save className="w-5 h-5 mr-2" />
              )}
              {profile ? 'Update Profile' : 'Create Profile'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
